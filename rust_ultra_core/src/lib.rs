#![allow(clippy::missing_safety_doc)]

use std::io::{BufRead, BufReader, Read, Write};
use std::process::{Command, Stdio};
use std::{fs::File, io::Cursor};
use std::{io::BufWriter, path::Path};

use hmac::Mac;
use sha2::Digest;
use walkdir::WalkDir;
use zip::{write::FileOptions, CompressionMethod, ZipArchive, ZipWriter};

#[cfg(windows)]
use std::os::windows::ffi::{OsStrExt, OsStringExt};

#[cfg(windows)]
use windows_sys::Win32::Foundation::GetLastError;

#[cfg(windows)]
use windows_sys::Win32::Storage::FileSystem::GetCompressedFileSizeW;

const MAGIC: &[u8; 8] = b"ULTRA1\0\0";
const MAX_HEADER_LEN: usize = 16_000_000;

fn copy_with_buf<R: Read, W: Write>(r: &mut R, w: &mut W, buf: &mut [u8]) -> std::io::Result<u64> {
    let mut total = 0u64;
    loop {
        let n = r.read(buf)?;
        if n == 0 {
            break;
        }
        w.write_all(&buf[..n])?;
        total = total.saturating_add(n as u64);
    }
    Ok(total)
}

fn zip_should_store(name: &str) -> bool {
    let lower = name.trim().to_ascii_lowercase();
    if lower.ends_with('/') {
        return false;
    }
    let ext = match lower.rsplit_once('.') {
        Some((_, e)) => e,
        None => return false,
    };
    matches!(
        ext,
        "7z" | "aac"
            | "apk"
            | "avif"
            | "avi"
            | "bz2"
            | "cab"
            | "cr2"
            | "dng"
            | "docx"
            | "epub"
            | "flac"
            | "gif"
            | "gz"
            | "heic"
            | "heif"
            | "iso"
            | "jar"
            | "jpeg"
            | "jpg"
            | "jxl"
            | "m4a"
            | "m4v"
            | "mkv"
            | "mov"
            | "mp3"
            | "mp4"
            | "mpeg"
            | "mpg"
            | "odt"
            | "ogg"
            | "opus"
            | "pdf"
            | "png"
            | "pptx"
            | "rar"
            | "svgz"
            | "tgz"
            | "tif"
            | "tiff"
            | "webm"
            | "webp"
            | "wmv"
            | "xlsx"
            | "xz"
            | "zip"
            | "zst"
    )
}

#[repr(C)]
pub struct UltraBuf {
    pub ptr: *mut u8,
    pub len: usize,
}

#[no_mangle]
pub unsafe extern "C" fn ultra_sha256_hex(data_ptr: *const u8, data_len: usize) -> UltraBuf {
    if data_ptr.is_null() && data_len != 0 {
        return null_buf();
    }
    let data = if data_len == 0 {
        &[]
    } else {
        unsafe { std::slice::from_raw_parts(data_ptr, data_len) }
    };
    let digest = sha2::Sha256::digest(data);
    let hex_s = hex::encode(digest);
    let mut out = hex_s.into_bytes();
    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_sha256_file_hex_w(
    path_ptr: *const u16,
    path_len: usize,
) -> UltraBuf {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return null_buf();
    }
    #[cfg(windows)]
    if path_ptr.is_null() || path_len == 0 {
        return null_buf();
    }
    let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
    let os_path = std::ffi::OsString::from_wide(wide);
    let path = std::path::PathBuf::from(os_path);
    let mut f = match std::fs::File::open(&path) {
        Ok(f) => f,
        Err(_) => return null_buf(),
    };

    let mut hasher = sha2::Sha256::new();
    let mut buf = vec![0u8; 1024 * 1024];
    loop {
        let n = match f.read(&mut buf) {
            Ok(0) => break,
            Ok(n) => n,
            Err(_) => return null_buf(),
        };
        hasher.update(&buf[..n]);
    }
    let digest = hasher.finalize();
    let hex_s = hex::encode(digest);
    let mut out = hex_s.into_bytes();
    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_r2_sigv4_hex(
    secret_key_ptr: *const u8,
    secret_key_len: usize,
    date_stamp_ptr: *const u8,
    date_stamp_len: usize,
    region_ptr: *const u8,
    region_len: usize,
    service_ptr: *const u8,
    service_len: usize,
    string_to_sign_ptr: *const u8,
    string_to_sign_len: usize,
) -> UltraBuf {
    if secret_key_ptr.is_null()
        || date_stamp_ptr.is_null()
        || region_ptr.is_null()
        || service_ptr.is_null()
        || string_to_sign_ptr.is_null()
    {
        return null_buf();
    }
    let secret_key = unsafe { std::slice::from_raw_parts(secret_key_ptr, secret_key_len) };
    let date_stamp = unsafe { std::slice::from_raw_parts(date_stamp_ptr, date_stamp_len) };
    let region = unsafe { std::slice::from_raw_parts(region_ptr, region_len) };
    let service = unsafe { std::slice::from_raw_parts(service_ptr, service_len) };
    let string_to_sign =
        unsafe { std::slice::from_raw_parts(string_to_sign_ptr, string_to_sign_len) };

    type HmacSha256 = hmac::Hmac<sha2::Sha256>;

    let mut k_aws4 = Vec::with_capacity(4 + secret_key.len());
    k_aws4.extend_from_slice(b"AWS4");
    k_aws4.extend_from_slice(secret_key);
    let k_date = match HmacSha256::new_from_slice(&k_aws4) {
        Ok(mut h) => {
            h.update(date_stamp);
            h.finalize().into_bytes().to_vec()
        }
        Err(_) => return null_buf(),
    };
    let k_region = match HmacSha256::new_from_slice(&k_date) {
        Ok(mut h) => {
            h.update(region);
            h.finalize().into_bytes().to_vec()
        }
        Err(_) => return null_buf(),
    };
    let k_service = match HmacSha256::new_from_slice(&k_region) {
        Ok(mut h) => {
            h.update(service);
            h.finalize().into_bytes().to_vec()
        }
        Err(_) => return null_buf(),
    };
    let k_signing = match HmacSha256::new_from_slice(&k_service) {
        Ok(mut h) => {
            h.update(b"aws4_request");
            h.finalize().into_bytes().to_vec()
        }
        Err(_) => return null_buf(),
    };
    let sig = match HmacSha256::new_from_slice(&k_signing) {
        Ok(mut h) => {
            h.update(string_to_sign);
            h.finalize().into_bytes()
        }
        Err(_) => return null_buf(),
    };
    let hex_s = hex::encode(sig);
    let mut out = hex_s.into_bytes();
    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

fn null_buf() -> UltraBuf {
    UltraBuf {
        ptr: std::ptr::null_mut(),
        len: 0,
    }
}

fn vec_into_ultrabuf(mut out: Vec<u8>) -> UltraBuf {
    if out.is_empty() {
        return null_buf();
    }
    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_free(ptr: *mut u8, len: usize) {
    if ptr.is_null() || len == 0 {
        return;
    }
    unsafe {
        drop(Vec::from_raw_parts(ptr, len, len));
    }
}

fn codec_allowed(allow: &Option<Vec<String>>, codec: &str) -> bool {
    match allow {
        None => true,
        Some(list) => list.iter().any(|c| c == codec),
    }
}

fn env_allow_codecs() -> Option<Vec<String>> {
    let raw = std::env::var("ULTRA_ALLOW_CODECS").ok()?;
    let raw = raw.trim().to_lowercase();
    if raw.is_empty() {
        return None;
    }
    let v = raw
        .split(',')
        .map(|s| s.trim())
        .filter(|s| !s.is_empty())
        .map(|s| s.to_string())
        .collect::<Vec<_>>();
    if v.is_empty() {
        None
    } else {
        Some(v)
    }
}

fn env_force_codec() -> Option<String> {
    let raw = std::env::var("ULTRA_FORCE_CODEC").ok()?;
    let raw = raw.trim().to_lowercase();
    if raw.is_empty() {
        None
    } else {
        Some(raw)
    }
}

fn json_obj_or_empty(meta_json: &[u8]) -> serde_json::Map<String, serde_json::Value> {
    let v: serde_json::Value = match serde_json::from_slice(meta_json) {
        Ok(v) => v,
        Err(_) => serde_json::Value::Object(serde_json::Map::new()),
    };
    match v {
        serde_json::Value::Object(m) => m,
        _ => serde_json::Map::new(),
    }
}

fn build_blob(
    base_meta: &serde_json::Map<String, serde_json::Value>,
    meta_add: &[(&str, serde_json::Value)],
    payload_c: &[u8],
) -> Option<Vec<u8>> {
    if payload_c.is_empty() {
        return None;
    }
    let mut m = base_meta.clone();
    for (k, v) in meta_add {
        m.insert((*k).to_string(), v.clone());
    }
    let header = match serde_json::to_vec(&serde_json::Value::Object(m)) {
        Ok(b) => b,
        Err(_) => return None,
    };
    if header.len() > MAX_HEADER_LEN {
        return None;
    }
    let mut out = Vec::with_capacity(MAGIC.len() + 4 + header.len() + payload_c.len());
    out.extend_from_slice(MAGIC);
    out.extend_from_slice(&(header.len() as u32).to_be_bytes());
    out.extend_from_slice(&header);
    out.extend_from_slice(payload_c);
    Some(out)
}

fn compress_bz2(input: &[u8]) -> Option<Vec<u8>> {
    let mut enc = bzip2::write::BzEncoder::new(Vec::new(), bzip2::Compression::best());
    enc.write_all(input).ok()?;
    enc.finish().ok()
}

fn compress_gz(input: &[u8]) -> Option<Vec<u8>> {
    let mut compressor = libdeflater::Compressor::new(libdeflater::CompressionLvl::best());
    let mut out = vec![0u8; compressor.gzip_compress_bound(input.len())];
    let written = compressor.gzip_compress(input, &mut out).ok()?;
    out.truncate(written);
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn compress_zlib(input: &[u8]) -> Option<Vec<u8>> {
    let mut compressor = libdeflater::Compressor::new(libdeflater::CompressionLvl::best());
    let mut out = vec![0u8; compressor.zlib_compress_bound(input.len())];
    let written = compressor.zlib_compress(input, &mut out).ok()?;
    out.truncate(written);
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn compress_xz(input: &[u8], level: u32) -> Option<Vec<u8>> {
    use xz2::stream::{Action, Check, Status, Stream};
    let mut stream = Stream::new_easy_encoder(level, Check::Crc64).ok()?;
    let mut out = Vec::new();
    let mut in_buf = input;
    loop {
        let status = stream.process_vec(in_buf, &mut out, Action::Finish).ok()?;
        in_buf = &[];
        if status == Status::StreamEnd {
            break;
        }
    }
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn compress_xz_check_none(input: &[u8], level: u32) -> Option<Vec<u8>> {
    use xz2::stream::{Action, Check, Status, Stream};
    let mut stream = Stream::new_easy_encoder(level, Check::None).ok()?;
    let mut out = Vec::new();
    let mut in_buf = input;
    loop {
        let status = stream.process_vec(in_buf, &mut out, Action::Finish).ok()?;
        in_buf = &[];
        if status == Status::StreamEnd {
            break;
        }
    }
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn compress_zstd(input: &[u8], level: i32) -> Option<Vec<u8>> {
    zstd::stream::encode_all(input, level).ok()
}

fn compress_brotli(input: &[u8], quality: u32, lgwin: u32) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let params = brotli::enc::BrotliEncoderParams {
        quality: quality as i32,
        lgwin: lgwin as i32,
        ..Default::default()
    };
    {
        let mut reader = std::io::Cursor::new(input);
        brotli::BrotliCompress(&mut reader, &mut out, &params).ok()?;
    }
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn decompress_bz2(input: &[u8]) -> Option<Vec<u8>> {
    let mut dec = bzip2::read::BzDecoder::new(std::io::Cursor::new(input));
    let mut out = Vec::new();
    dec.read_to_end(&mut out).ok()?;
    Some(out)
}

fn decompress_gz(input: &[u8]) -> Option<Vec<u8>> {
    let mut dec = flate2::read::GzDecoder::new(std::io::Cursor::new(input));
    let mut out = Vec::new();
    dec.read_to_end(&mut out).ok()?;
    Some(out)
}

fn decompress_zlib(input: &[u8]) -> Option<Vec<u8>> {
    let mut dec = flate2::read::ZlibDecoder::new(std::io::Cursor::new(input));
    let mut out = Vec::new();
    dec.read_to_end(&mut out).ok()?;
    Some(out)
}

fn decompress_lzma_auto(input: &[u8]) -> Option<Vec<u8>> {
    use xz2::stream::{Action, Status, Stream};
    let mut stream = Stream::new_auto_decoder(u64::MAX, 0).ok()?;
    let mut out = Vec::new();
    let mut in_buf = input;
    loop {
        let status = stream.process_vec(in_buf, &mut out, Action::Finish).ok()?;
        in_buf = &[];
        if status == Status::StreamEnd {
            break;
        }
    }
    if out.is_empty() {
        None
    } else {
        Some(out)
    }
}

fn decompress_zstd(input: &[u8]) -> Option<Vec<u8>> {
    zstd::stream::decode_all(std::io::Cursor::new(input)).ok()
}

fn decompress_brotli(input: &[u8]) -> Option<Vec<u8>> {
    let mut out = Vec::new();
    let mut reader = std::io::Cursor::new(input);
    brotli::BrotliDecompress(&mut reader, &mut out).ok()?;
    Some(out)
}

fn parse_ultra_header(ultra: &[u8]) -> Option<(usize, &[u8], &[u8])> {
    if ultra.len() < 12 {
        return None;
    }
    if &ultra[..8] != MAGIC {
        return None;
    }
    let header_len = u32::from_be_bytes(ultra[8..12].try_into().ok()?) as usize;
    if header_len > MAX_HEADER_LEN {
        return None;
    }
    if ultra.len() < 12 + header_len {
        return None;
    }
    let header_b = &ultra[12..12 + header_len];
    let payload_c = &ultra[12 + header_len..];
    if payload_c.is_empty() {
        return None;
    }
    Some((header_len, header_b, payload_c))
}

fn meta_get_str(meta: &serde_json::Value, key: &str) -> Option<String> {
    match meta.get(key) {
        Some(serde_json::Value::String(s)) => Some(s.trim().to_lowercase()),
        Some(v) => Some(v.to_string().trim_matches('"').trim().to_lowercase()),
        None => None,
    }
}

fn parse_ffprobe_fps(raw: &serde_json::Value) -> f64 {
    let s = match raw {
        serde_json::Value::String(s) => s.trim(),
        serde_json::Value::Number(n) => {
            if let Some(v) = n.as_f64() {
                return v;
            }
            return 0.0;
        }
        _ => return 0.0,
    };
    if s.is_empty() {
        return 0.0;
    }
    if let Some((a, b)) = s.split_once('/') {
        let a = a.trim().parse::<f64>().unwrap_or(0.0);
        let b = b.trim().parse::<f64>().unwrap_or(0.0);
        if b == 0.0 {
            0.0
        } else {
            a / b
        }
    } else {
        s.parse::<f64>().unwrap_or(0.0)
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_basic_info_json_w(
    path_ptr: *const u16,
    path_len: usize,
) -> UltraBuf {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return null_buf();
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return null_buf();
        }
        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);

        let out = match Command::new("ffprobe")
            .args([
                "-v",
                "error",
                "-show_format",
                "-show_streams",
                "-select_streams",
                "v:0",
                "-of",
                "json",
            ])
            .arg(&path)
            .stdin(Stdio::null())
            .stderr(Stdio::null())
            .stdout(Stdio::piped())
            .output()
        {
            Ok(o) => o,
            Err(_) => return null_buf(),
        };
        if !out.status.success() || out.stdout.is_empty() {
            return null_buf();
        }

        let v: serde_json::Value = match serde_json::from_slice(&out.stdout) {
            Ok(v) => v,
            Err(_) => return null_buf(),
        };

        let mut video_stream: Option<&serde_json::Value> = None;
        if let Some(streams) = v.get("streams").and_then(|x| x.as_array()) {
            for s in streams {
                if s.get("codec_type").and_then(|x| x.as_str()) == Some("video") {
                    video_stream = Some(s);
                    break;
                }
            }
            if video_stream.is_none() && !streams.is_empty() {
                video_stream = streams.first();
            }
        }
        let Some(vs) = video_stream else {
            return null_buf();
        };

        let width = vs.get("width").and_then(|x| x.as_i64()).unwrap_or(0);
        let height = vs.get("height").and_then(|x| x.as_i64()).unwrap_or(0);
        let codec = vs
            .get("codec_name")
            .and_then(|x| x.as_str())
            .unwrap_or("")
            .to_string();
        let fps = parse_ffprobe_fps(vs.get("r_frame_rate").unwrap_or(&serde_json::Value::Null));

        let fmt = v.get("format").unwrap_or(&serde_json::Value::Null);
        let duration = fmt
            .get("duration")
            .and_then(|x| x.as_str())
            .unwrap_or("0")
            .trim()
            .parse::<f64>()
            .unwrap_or(0.0);
        let bitrate = fmt
            .get("bit_rate")
            .and_then(|x| x.as_str())
            .unwrap_or("0")
            .trim()
            .parse::<i64>()
            .unwrap_or(0);
        let size = fmt
            .get("size")
            .and_then(|x| x.as_str())
            .unwrap_or("0")
            .trim()
            .parse::<i64>()
            .unwrap_or(0);

        let mut o = serde_json::Map::new();
        o.insert("width".to_string(), serde_json::Value::Number(width.into()));
        o.insert(
            "height".to_string(),
            serde_json::Value::Number(height.into()),
        );
        o.insert(
            "duration".to_string(),
            serde_json::Value::Number(
                serde_json::Number::from_f64(duration).unwrap_or_else(|| 0.into()),
            ),
        );
        o.insert(
            "bitrate".to_string(),
            serde_json::Value::Number(bitrate.into()),
        );
        o.insert(
            "fps".to_string(),
            serde_json::Value::Number(
                serde_json::Number::from_f64(fps).unwrap_or_else(|| 0.into()),
            ),
        );
        o.insert("codec".to_string(), serde_json::Value::String(codec));
        o.insert("size".to_string(), serde_json::Value::Number(size.into()));

        let bytes = match serde_json::to_vec(&serde_json::Value::Object(o)) {
            Ok(b) => b,
            Err(_) => return null_buf(),
        };
        vec_into_ultrabuf(bytes)
    }
}

fn wide_path(path_ptr: *const u16, path_len: usize) -> Option<std::path::PathBuf> {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        None
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return None;
        }
        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        Some(std::path::PathBuf::from(os_path))
    }
}

fn dir_size_bytes_lossless(folder: &Path) -> u64 {
    if !folder.is_dir() {
        return 0;
    }

    let mut total: u64 = 0;
    for entry in WalkDir::new(folder)
        .follow_links(false)
        .into_iter()
        .filter_entry(|e| {
            let name = e.file_name().to_string_lossy();
            let low = name.to_ascii_lowercase();
            !low.starts_with(".ultra_backup_3d_")
        })
        .filter_map(|e| e.ok())
    {
        if !entry.file_type().is_file() {
            continue;
        }
        if let Ok(md) = entry.metadata() {
            total = total.saturating_add(md.len());
        }
    }
    total
}

#[cfg(windows)]
fn file_size_on_disk_bytes(path: &Path) -> Option<u64> {
    let wide: Vec<u16> = path
        .as_os_str()
        .encode_wide()
        .chain(std::iter::once(0))
        .collect();

    let mut high: u32 = 0;
    let low = unsafe { GetCompressedFileSizeW(wide.as_ptr(), &mut high as *mut u32) };
    if low == 0xFFFF_FFFF {
        let err = unsafe { GetLastError() };
        if err != 0 {
            return std::fs::metadata(path).ok().map(|m| m.len());
        }
    }
    Some(((high as u64) << 32) | (low as u64))
}

#[cfg(windows)]
fn dir_size_on_disk_bytes(folder: &Path) -> Option<u64> {
    if !folder.is_dir() {
        return Some(0);
    }

    let mut total: u64 = 0;
    for entry in WalkDir::new(folder)
        .follow_links(false)
        .into_iter()
        .filter_entry(|e| {
            let name = e.file_name().to_string_lossy();
            let low = name.to_ascii_lowercase();
            !low.starts_with(".ultra_backup_3d_")
        })
        .filter_map(|e| e.ok())
    {
        if !entry.file_type().is_file() {
            continue;
        }
        let p = entry.path();
        let bytes = file_size_on_disk_bytes(p)
            .or_else(|| entry.metadata().ok().map(|m| m.len()))
            .unwrap_or(0);
        total = total.saturating_add(bytes);
    }
    Some(total)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_dir_size_bytes_w(path_ptr: *const u16, path_len: usize) -> u64 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return 0;
    }
    #[cfg(windows)]
    {
        let folder = match wide_path(path_ptr, path_len) {
            Some(p) => p,
            None => return 0,
        };
        dir_size_bytes_lossless(&folder)
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_dir_size_on_disk_bytes_i_w(
    path_ptr: *const u16,
    path_len: usize,
) -> i64 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return -1;
    }
    #[cfg(windows)]
    {
        let folder = match wide_path(path_ptr, path_len) {
            Some(p) => p,
            None => return -1,
        };
        match dir_size_on_disk_bytes(&folder) {
            Some(v) => {
                if v > i64::MAX as u64 {
                    i64::MAX
                } else {
                    v as i64
                }
            }
            None => -1,
        }
    }
}

fn recompress_zip_container_lossless(path: &std::path::Path) -> Option<Vec<u8>> {
    let original_size = std::fs::metadata(path).ok().map(|m| m.len()).unwrap_or(0);
    let f = File::open(path).ok()?;
    let mut zin = ZipArchive::new(BufReader::new(f)).ok()?;

    let mut cap: usize = 0;
    if original_size > 0 && original_size <= (512 * 1024 * 1024) {
        cap = original_size as usize;
    }
    let mut out = Cursor::new(Vec::with_capacity(cap));
    let mut buf = vec![0u8; 1024 * 1024];
    {
        let mut zout = ZipWriter::new(&mut out);
        for i in 0..zin.len() {
            let mut file = zin.by_index(i).ok()?;
            let name = file.name().to_string();

            let mut options = if zip_should_store(&name) {
                FileOptions::<()>::default().compression_method(CompressionMethod::Stored)
            } else {
                FileOptions::<()>::default()
                    .compression_method(CompressionMethod::Deflated)
                    .compression_level(Some(9))
            };
            if let Some(dt) = file.last_modified() {
                options = options.last_modified_time(dt);
            }
            if let Some(mode) = file.unix_mode() {
                options = options.unix_permissions(mode);
            }

            if file.is_dir() {
                zout.add_directory(name, options).ok()?;
                continue;
            }

            zout.start_file(name, options).ok()?;
            copy_with_buf(&mut file, &mut zout, &mut buf).ok()?;
        }
        zout.finish().ok()?;
    }

    let out_b = out.into_inner();
    if original_size > 0 && (out_b.len() as u64) >= original_size {
        return None;
    }
    if out_b.is_empty() {
        None
    } else {
        Some(out_b)
    }
}

fn zip_folder_to_path_lossless(folder: &Path, out_path: &Path) -> bool {
    if !folder.is_dir() {
        return false;
    }
    if let Some(parent) = out_path.parent() {
        if std::fs::create_dir_all(parent).is_err() {
            return false;
        }
    }

    let base_folder = folder
        .file_name()
        .map(|s| s.to_string_lossy().to_string())
        .unwrap_or_else(|| "carpeta".to_string());

    let out_f = match File::create(out_path) {
        Ok(f) => f,
        Err(_) => return false,
    };
    let out_w = BufWriter::with_capacity(1024 * 1024, out_f);
    let mut zout = ZipWriter::new(out_w);

    let base_opts = FileOptions::<()>::default()
        .compression_method(CompressionMethod::Deflated)
        .compression_level(Some(9));

    let mut buf = vec![0u8; 1024 * 1024];
    for entry in WalkDir::new(folder)
        .follow_links(false)
        .into_iter()
        .filter_map(|e| e.ok())
    {
        if !entry.file_type().is_file() {
            continue;
        }

        let path = entry.path();
        let rel = match path.strip_prefix(folder) {
            Ok(p) => p,
            Err(_) => continue,
        };
        let rel_s = rel.to_string_lossy().replace('\\', "/");
        let name = format!("{}/{}", base_folder, rel_s);

        let mut opts = if zip_should_store(&name) {
            FileOptions::<()>::default().compression_method(CompressionMethod::Stored)
        } else {
            base_opts
        };
        #[cfg(windows)]
        {
            if let Ok(md) = entry.metadata() {
                use std::os::windows::fs::MetadataExt;
                let attrs = md.file_attributes();
                if (attrs & 0x1) != 0 {
                    opts = opts.unix_permissions(0o444);
                }
            }
        }

        if zout.start_file(name, opts).is_err() {
            return false;
        }
        let mut f = match File::open(path) {
            Ok(f) => f,
            Err(_) => return false,
        };
        if copy_with_buf(&mut f, &mut zout, &mut buf).is_err() {
            return false;
        }
    }

    if zout.finish().is_err() {
        return false;
    }

    match std::fs::metadata(out_path) {
        Ok(m) => m.len() > 0,
        Err(_) => false,
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_recompress_zip_container_lossless_w(
    path_ptr: *const u16,
    path_len: usize,
) -> UltraBuf {
    let path = match wide_path(path_ptr, path_len) {
        Some(p) => p,
        None => return null_buf(),
    };
    let out_b = match recompress_zip_container_lossless(&path) {
        Some(b) => b,
        None => return null_buf(),
    };
    vec_into_ultrabuf(out_b)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_optimize_office_zip_lossless_w(
    path_ptr: *const u16,
    path_len: usize,
) -> UltraBuf {
    let path = match wide_path(path_ptr, path_len) {
        Some(p) => p,
        None => return null_buf(),
    };
    let out_b = match recompress_zip_container_lossless(&path) {
        Some(b) => b,
        None => return null_buf(),
    };
    vec_into_ultrabuf(out_b)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_zip_folder_to_zip_w(
    folder_ptr: *const u16,
    folder_len: usize,
    out_ptr: *const u16,
    out_len: usize,
) -> i32 {
    let folder = match wide_path(folder_ptr, folder_len) {
        Some(p) => p,
        None => return 0,
    };
    let out_path = match wide_path(out_ptr, out_len) {
        Some(p) => p,
        None => return 0,
    };
    if zip_folder_to_path_lossless(&folder, &out_path) {
        1
    } else {
        0
    }
}

fn pack_bytes(payload: &[u8], meta_json: &[u8]) -> Option<Vec<u8>> {
    if payload.is_empty() {
        return None;
    }
    let base_meta = json_obj_or_empty(meta_json);
    let force_codec = env_force_codec();
    let allow_codecs = env_allow_codecs();

    let mut best: Option<Vec<u8>> = None;
    let mut best_forced: Option<Vec<u8>> = None;

    let mut consider = |blob: Option<Vec<u8>>| {
        let Some(blob) = blob else { return };
        if best.as_ref().is_none_or(|b| blob.len() < b.len()) {
            best = Some(blob.clone());
        }
        let Some(ref fc) = force_codec else { return };

        let header_len =
            u32::from_be_bytes(blob[8..12].try_into().unwrap_or([0, 0, 0, 0])) as usize;
        if blob.len() < 12 + header_len {
            return;
        }
        let header_b = &blob[12..12 + header_len];
        let meta_v: serde_json::Value = match serde_json::from_slice(header_b) {
            Ok(v) => v,
            Err(_) => return,
        };
        let c = meta_get_str(&meta_v, "c").unwrap_or_default();
        let f = meta_get_str(&meta_v, "f").unwrap_or_default();
        let ok = if fc == "raw" { f == "raw" } else { c == *fc };
        if ok && best_forced.as_ref().is_none_or(|b| blob.len() < b.len()) {
            best_forced = Some(blob);
        }
    };

    if codec_allowed(&allow_codecs, "bz2") {
        consider(build_blob(
            &base_meta,
            &[("c", serde_json::Value::String("bz2".to_string()))],
            &compress_bz2(payload).unwrap_or_default(),
        ));
    }
    if codec_allowed(&allow_codecs, "gz") {
        consider(build_blob(
            &base_meta,
            &[("c", serde_json::Value::String("gz".to_string()))],
            &compress_gz(payload).unwrap_or_default(),
        ));
    }
    if codec_allowed(&allow_codecs, "zlib") {
        consider(build_blob(
            &base_meta,
            &[("c", serde_json::Value::String("zlib".to_string()))],
            &compress_zlib(payload).unwrap_or_default(),
        ));
    }
    if codec_allowed(&allow_codecs, "lzma") {
        if let Some(c) = compress_xz(payload, 9) {
            consider(build_blob(
                &base_meta,
                &[("c", serde_json::Value::String("lzma".to_string()))],
                &c,
            ));
        }
        if let Some(c) = compress_xz_check_none(payload, 9) {
            consider(build_blob(
                &base_meta,
                &[("c", serde_json::Value::String("lzma".to_string()))],
                &c,
            ));
        }
    }
    if codec_allowed(&allow_codecs, "zstd") {
        if let Some(c) = compress_zstd(payload, 22) {
            consider(build_blob(
                &base_meta,
                &[("c", serde_json::Value::String("zstd".to_string()))],
                &c,
            ));
        }
    }
    if codec_allowed(&allow_codecs, "br") || codec_allowed(&allow_codecs, "brotli") {
        for (q, w) in [(11, 24), (11, 22), (11, 0)] {
            if let Some(c) = compress_brotli(payload, q, w) {
                consider(build_blob(
                    &base_meta,
                    &[("c", serde_json::Value::String("br".to_string()))],
                    &c,
                ));
            }
        }
    }

    if force_codec.is_some() && best_forced.is_some() {
        best_forced
    } else {
        best
    }
}

fn unpack_payload_only(ultra: &[u8]) -> Option<Vec<u8>> {
    let (_header_len, header_b, payload_c) = parse_ultra_header(ultra)?;
    let meta_v: serde_json::Value =
        serde_json::from_slice(header_b).unwrap_or(serde_json::Value::Null);
    let c = meta_get_str(&meta_v, "c").unwrap_or_default();
    let f = meta_get_str(&meta_v, "f").unwrap_or_default();
    if f == "raw" || c == "7z" {
        return None;
    }
    match c.as_str() {
        "bz2" | "bzip2" => decompress_bz2(payload_c),
        "gz" | "gzip" => decompress_gz(payload_c),
        "zlib" | "deflate" => decompress_zlib(payload_c),
        "zstd" => decompress_zstd(payload_c),
        "br" | "brotli" => decompress_brotli(payload_c),
        "lzma" | "" => decompress_lzma_auto(payload_c),
        _ => None,
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_pack(
    payload_ptr: *const u8,
    payload_len: usize,
    meta_ptr: *const u8,
    meta_len: usize,
) -> UltraBuf {
    if payload_ptr.is_null() || payload_len == 0 {
        return null_buf();
    }
    let payload = unsafe { std::slice::from_raw_parts(payload_ptr, payload_len) };
    let meta_json = if meta_ptr.is_null() || meta_len == 0 {
        &[][..]
    } else {
        unsafe { std::slice::from_raw_parts(meta_ptr, meta_len) }
    };

    let Some(mut out) = pack_bytes(payload, meta_json) else {
        return null_buf();
    };

    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_pack_file_to_path_w(
    in_path_ptr: *const u16,
    in_path_len: usize,
    meta_ptr: *const u8,
    meta_len: usize,
    out_path_ptr: *const u16,
    out_path_len: usize,
) -> i32 {
    let in_path = match wide_path(in_path_ptr, in_path_len) {
        Some(p) => p,
        None => return 0,
    };
    let out_path = match wide_path(out_path_ptr, out_path_len) {
        Some(p) => p,
        None => return 0,
    };
    let meta_json = if meta_ptr.is_null() || meta_len == 0 {
        &[][..]
    } else {
        unsafe { std::slice::from_raw_parts(meta_ptr, meta_len) }
    };

    let payload = match std::fs::read(&in_path) {
        Ok(b) => b,
        Err(_) => return 0,
    };

    let out = match pack_bytes(&payload, meta_json) {
        Some(b) => b,
        None => return 0,
    };
    if std::fs::write(&out_path, out).is_err() {
        return 0;
    }
    1
}

#[no_mangle]
pub unsafe extern "C" fn ultra_unpack(ultra_ptr: *const u8, ultra_len: usize) -> UltraBuf {
    if ultra_ptr.is_null() || ultra_len == 0 {
        return null_buf();
    }
    let ultra = unsafe { std::slice::from_raw_parts(ultra_ptr, ultra_len) };
    let (_header_len, header_b, payload_c) = match parse_ultra_header(ultra) {
        Some(v) => v,
        None => return null_buf(),
    };

    let meta_v: serde_json::Value = match serde_json::from_slice(header_b) {
        Ok(v) => v,
        Err(_) => serde_json::Value::Null,
    };
    let c = meta_get_str(&meta_v, "c").unwrap_or_default();
    let f = meta_get_str(&meta_v, "f").unwrap_or_default();
    if f == "raw" || c == "7z" {
        return null_buf();
    }

    let payload = match c.as_str() {
        "bz2" | "bzip2" => decompress_bz2(payload_c),
        "gz" | "gzip" => decompress_gz(payload_c),
        "zlib" | "deflate" => decompress_zlib(payload_c),
        "zstd" => decompress_zstd(payload_c),
        "br" | "brotli" => decompress_brotli(payload_c),
        "lzma" | "" => decompress_lzma_auto(payload_c),
        _ => None,
    };
    let Some(payload) = payload else {
        return null_buf();
    };

    if header_b.len() > u32::MAX as usize {
        return null_buf();
    }
    let mut out = Vec::with_capacity(4 + header_b.len() + payload.len());
    out.extend_from_slice(&(header_b.len() as u32).to_be_bytes());
    out.extend_from_slice(header_b);
    out.extend_from_slice(&payload);
    let ptr = out.as_mut_ptr();
    let len = out.len();
    std::mem::forget(out);
    UltraBuf { ptr, len }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_unpack_file_to_path_w(
    in_path_ptr: *const u16,
    in_path_len: usize,
    out_path_ptr: *const u16,
    out_path_len: usize,
) -> i32 {
    let in_path = match wide_path(in_path_ptr, in_path_len) {
        Some(p) => p,
        None => return 0,
    };
    let out_path = match wide_path(out_path_ptr, out_path_len) {
        Some(p) => p,
        None => return 0,
    };
    let ultra = match std::fs::read(&in_path) {
        Ok(b) => b,
        Err(_) => return 0,
    };
    let payload = match unpack_payload_only(&ultra) {
        Some(b) => b,
        None => return 0,
    };
    if std::fs::write(&out_path, payload).is_err() {
        return 0;
    }
    1
}

#[no_mangle]
pub unsafe extern "C" fn ultra_gray_visual_complexity_i(
    gray_ptr: *const u8,
    gray_len: usize,
) -> i32 {
    if gray_ptr.is_null() || gray_len == 0 {
        return -1;
    }
    let gray = unsafe { std::slice::from_raw_parts(gray_ptr, gray_len) };

    let mut n: f64 = 0.0;
    let mut mean: f64 = 0.0;
    let mut m2: f64 = 0.0;
    for &b in gray {
        n += 1.0;
        let x = b as f64;
        let delta = x - mean;
        mean += delta / n;
        let delta2 = x - mean;
        m2 += delta * delta2;
    }
    if n <= 1.0 {
        return 50;
    }
    let var = m2 / n;
    let score = (var / 100.0) as i32;
    score.clamp(0, 100)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_gray_edge_density_i(
    gray_ptr: *const u8,
    gray_len: usize,
    threshold: u8,
) -> i32 {
    if gray_ptr.is_null() || gray_len == 0 {
        return -1;
    }
    let gray = unsafe { std::slice::from_raw_parts(gray_ptr, gray_len) };
    let mut n_edge: u64 = 0;
    for &b in gray {
        if b > threshold {
            n_edge += 1;
        }
    }
    let total = gray.len() as u64;
    if total == 0 {
        return -1;
    }
    let pct = (n_edge * 100) / total;
    (pct as i32).clamp(0, 100)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_rgb_adjacent_diff_score_i(
    rgb_ptr: *const u8,
    rgb_len: usize,
    width: u32,
    height: u32,
) -> i32 {
    if rgb_ptr.is_null() || rgb_len == 0 || width == 0 || height == 0 {
        return -1;
    }
    let expected = (width as usize)
        .saturating_mul(height as usize)
        .saturating_mul(3);
    if expected == 0 || expected > rgb_len {
        return -1;
    }
    let rgb = unsafe { std::slice::from_raw_parts(rgb_ptr, expected) };
    let w = width as usize;
    let h = height as usize;

    let mut total_diff: u64 = 0;
    let mut count: u64 = 0;
    for y in 0..h {
        let row = y * w;
        for x in 0..(w.saturating_sub(1)) {
            let i = (row + x) * 3;
            let j = i + 3;
            let dr = (rgb[i] as i16 - rgb[j] as i16).unsigned_abs() as u64;
            let dg = (rgb[i + 1] as i16 - rgb[j + 1] as i16).unsigned_abs() as u64;
            let db = (rgb[i + 2] as i16 - rgb[j + 2] as i16).unsigned_abs() as u64;
            total_diff += dr + dg + db;
            count += 1;
        }
    }
    if count == 0 {
        return 0;
    }
    let avg = total_diff as f64 / (count as f64) / 3.0;
    let score = (100.0 - avg) as i32;
    score.clamp(0, 100)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_gray_noise_level_i(
    gray_ptr: *const u8,
    gray_len: usize,
    width: u32,
    height: u32,
) -> i32 {
    if gray_ptr.is_null() || gray_len == 0 || width == 0 || height == 0 {
        return -1;
    }
    let expected = (width as usize).saturating_mul(height as usize);
    if expected == 0 || expected > gray_len {
        return -1;
    }
    let gray = unsafe { std::slice::from_raw_parts(gray_ptr, expected) };
    let mut sum: u64 = 0;
    for &b in gray {
        sum += b as u64;
    }
    let n = expected as f64;
    if n <= 0.0 {
        return -1;
    }
    let noise = (sum as f64) / n;
    let score = (noise * 2.0) as i32;
    score.clamp(0, 100)
}

#[no_mangle]
pub unsafe extern "C" fn ultra_gray_text_region_flag_i(
    gray_ptr: *const u8,
    gray_len: usize,
    width: u32,
    height: u32,
) -> i32 {
    if gray_ptr.is_null() || gray_len == 0 || width == 0 || height == 0 {
        return -1;
    }
    let expected = (width as usize).saturating_mul(height as usize);
    if expected == 0 || expected > gray_len {
        return -1;
    }
    let gray = unsafe { std::slice::from_raw_parts(gray_ptr, expected) };
    let mut n: u64 = 0;
    for &b in gray {
        if !(55..=200).contains(&b) {
            n += 1;
        }
    }
    let total = expected as f64;
    let ratio = (n as f64) / total;
    if ratio > 0.1 && ratio < 0.9 {
        1
    } else {
        0
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_rgb_skin_ratio_flag_i(
    rgb_ptr: *const u8,
    rgb_len: usize,
    width: u32,
    height: u32,
) -> i32 {
    if rgb_ptr.is_null() || rgb_len == 0 || width == 0 || height == 0 {
        return -1;
    }
    let expected = (width as usize)
        .saturating_mul(height as usize)
        .saturating_mul(3);
    if expected == 0 || expected > rgb_len {
        return -1;
    }
    let rgb = unsafe { std::slice::from_raw_parts(rgb_ptr, expected) };
    let mut skin: u64 = 0;
    let total = (width as u64).saturating_mul(height as u64);
    if total == 0 {
        return -1;
    }
    for i in (0..expected).step_by(3) {
        let r = rgb[i] as i32;
        let g = rgb[i + 1] as i32;
        let b = rgb[i + 2] as i32;
        if r > 95
            && g > 40
            && b > 20
            && r > g
            && r > b
            && (r - g).abs() > 15
            && (r - g) > 15
            && (r - b) > 15
        {
            skin += 1;
        }
    }
    let ratio = (skin as f64) / (total as f64);
    if ratio > 0.05 {
        1
    } else {
        0
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_complexity_i_w(
    path_ptr: *const u16,
    path_len: usize,
    vframes: u32,
) -> i32 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        let _ = vframes;
        return -1;
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return -1;
        }

        let frames = if vframes == 0 { 10 } else { vframes.min(50) };
        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);

        let mut child = match Command::new("ffmpeg")
            .args(["-v", "error", "-i"])
            .arg(&path)
            .args([
                "-vf",
                "select=eq(pict_type\\,I)",
                "-vframes",
                &frames.to_string(),
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-",
            ])
            .stdin(Stdio::null())
            .stderr(Stdio::null())
            .stdout(Stdio::piped())
            .spawn()
        {
            Ok(c) => c,
            Err(_) => return -1,
        };

        let mut stdout = match child.stdout.take() {
            Some(s) => s,
            None => return -1,
        };

        let mut buf = [0u8; 64 * 1024];
        let mut n_total: u64 = 0;
        let mut mean: f64 = 0.0;
        let mut m2: f64 = 0.0;

        loop {
            let n = match stdout.read(&mut buf) {
                Ok(0) => break,
                Ok(n) => n,
                Err(_) => {
                    let _ = child.kill();
                    return -1;
                }
            };
            for &b in &buf[..n] {
                n_total += 1;
                let x = b as f64;
                let delta = x - mean;
                mean += delta / (n_total as f64);
                let delta2 = x - mean;
                m2 += delta * delta2;
            }
        }

        let _ = child.wait();
        if n_total < 2 {
            return 50;
        }

        let var = m2 / ((n_total - 1) as f64);
        let std = var.sqrt();
        let score = (std / 255.0 * 100.0) as i32;
        score.clamp(0, 100)
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_bitrate_variance_i_w(
    path_ptr: *const u16,
    path_len: usize,
    max_frames: u32,
) -> i32 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        let _ = max_frames;
        return -1;
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return -1;
        }

        let max_n = if max_frames == 0 {
            0usize
        } else {
            (max_frames as usize).min(200_000)
        };

        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);

        let mut child = match Command::new("ffprobe")
            .args([
                "-v",
                "error",
                "-show_frames",
                "-select_streams",
                "v:0",
                "-show_entries",
                "frame=pkt_size",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
            ])
            .arg(&path)
            .stdin(Stdio::null())
            .stderr(Stdio::null())
            .stdout(Stdio::piped())
            .spawn()
        {
            Ok(c) => c,
            Err(_) => return -1,
        };

        let stdout = match child.stdout.take() {
            Some(s) => s,
            None => return -1,
        };

        let mut reader = BufReader::new(stdout);
        let mut line = String::new();

        let mut n_total: u64 = 0;
        let mut mean: f64 = 0.0;
        let mut m2: f64 = 0.0;

        loop {
            line.clear();
            match reader.read_line(&mut line) {
                Ok(0) => break,
                Ok(_) => {}
                Err(_) => {
                    let _ = child.kill();
                    return -1;
                }
            }

            if max_n > 0 && (n_total as usize) >= max_n {
                break;
            }

            let s = line.trim();
            if s.is_empty() {
                continue;
            }
            let v: u64 = match s.parse() {
                Ok(v) => v,
                Err(_) => continue,
            };

            n_total += 1;
            let x = v as f64;
            let delta = x - mean;
            mean += delta / (n_total as f64);
            let delta2 = x - mean;
            m2 += delta * delta2;
        }

        let _ = child.wait();

        if n_total < 2 || mean <= 0.0 {
            return 30;
        }

        let var = m2 / ((n_total - 1) as f64);
        let std = var.sqrt();
        let ratio = std / mean;
        let score = (ratio * 100.0) as i32;
        score.clamp(0, 100)
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_probe_summary_w(
    path_ptr: *const u16,
    path_len: usize,
) -> UltraBuf {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return null_buf();
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return null_buf();
        }

        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);

        let output = match Command::new("ffprobe")
            .args([
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "format=duration,bit_rate,size:stream=codec_type,codec_name,profile,level,pix_fmt,width,height,r_frame_rate,avg_frame_rate",
                "-of",
                "json",
            ])
            .arg(&path)
            .stdin(Stdio::null())
            .stderr(Stdio::null())
            .output()
        {
            Ok(o) => o,
            Err(_) => return null_buf(),
        };

        if !output.status.success() {
            return null_buf();
        }
        if output.stdout.is_empty() {
            return null_buf();
        }

        let mut out = output.stdout;
        let ptr = out.as_mut_ptr();
        let len = out.len();
        std::mem::forget(out);
        UltraBuf { ptr, len }
    }
}

#[no_mangle]
pub unsafe extern "C" fn ultra_entropy_bits_per_byte(data_ptr: *const u8, data_len: usize) -> f64 {
    if data_ptr.is_null() && data_len != 0 {
        return 0.0;
    }
    if data_len == 0 {
        return 0.0;
    }
    let data = unsafe { std::slice::from_raw_parts(data_ptr, data_len) };
    let mut counts = [0u32; 256];
    for &b in data {
        counts[b as usize] = counts[b as usize].saturating_add(1);
    }
    let n = data_len as f64;
    let mut ent = 0.0f64;
    for &c in &counts {
        if c == 0 {
            continue;
        }
        let p = (c as f64) / n;
        ent -= p * p.log2();
    }
    ent
}

fn escape_lavfi_movie_path(p: &str) -> String {
    let mut s = p.replace('\\', "/");
    s = s.replace(':', "\\:");
    s
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_scene_count_i_w(path_ptr: *const u16, path_len: usize) -> i32 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return -1;
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return -1;
        }
        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);
        let p = match path.to_str() {
            Some(s) => s,
            None => return 1,
        };
        let movie = escape_lavfi_movie_path(p);
        let filter = format!("movie={},select=gt(scene\\,0.3),showinfo", movie);

        let out = match Command::new("ffprobe")
            .args(["-v", "error", "-f", "lavfi"])
            .arg(filter)
            .args([
                "-show_entries",
                "frame=pkt_pts_time",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                "-",
            ])
            .stdin(Stdio::null())
            .stderr(Stdio::null())
            .stdout(Stdio::piped())
            .output()
        {
            Ok(o) => o,
            Err(_) => return 1,
        };
        if !out.status.success() {
            return 1;
        }
        let s = String::from_utf8_lossy(&out.stdout);
        let mut n = 0i32;
        for line in s.lines() {
            if !line.trim().is_empty() {
                n = n.saturating_add(1);
            }
        }
        if n <= 0 {
            1
        } else {
            n
        }
    }
}

fn parse_num_after(hay: &str, needle: &str) -> Option<i64> {
    let idx = hay.find(needle)?;
    let mut i = idx + needle.len();
    while i < hay.len() && hay.as_bytes()[i].is_ascii_whitespace() {
        i += 1;
    }
    let start = i;
    while i < hay.len() && hay.as_bytes()[i].is_ascii_digit() {
        i += 1;
    }
    if i == start {
        return None;
    }
    hay[start..i].parse::<i64>().ok()
}

#[no_mangle]
pub unsafe extern "C" fn ultra_video_motion_level_i_w(
    path_ptr: *const u16,
    path_len: usize,
) -> i32 {
    #[cfg(not(windows))]
    {
        let _ = path_ptr;
        let _ = path_len;
        return -1;
    }
    #[cfg(windows)]
    {
        if path_ptr.is_null() || path_len == 0 {
            return -1;
        }
        let wide = unsafe { std::slice::from_raw_parts(path_ptr, path_len) };
        let os_path = std::ffi::OsString::from_wide(wide);
        let path = std::path::PathBuf::from(os_path);

        let mut child = match Command::new("ffmpeg")
            .args(["-i"])
            .arg(&path)
            .args([
                "-vf",
                "select=not(mod(n\\,1000)),mpdecimate",
                "-f",
                "null",
                "-",
            ])
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::piped())
            .spawn()
        {
            Ok(c) => c,
            Err(_) => return -1,
        };

        let stderr = match child.stderr.take() {
            Some(s) => s,
            None => return -1,
        };
        let mut reader = BufReader::new(stderr);
        let mut line = String::new();
        let mut last_frame: Option<i64> = None;
        let mut last_dup: Option<i64> = None;

        loop {
            line.clear();
            match reader.read_line(&mut line) {
                Ok(0) => break,
                Ok(_) => {}
                Err(_) => {
                    let _ = child.kill();
                    return -1;
                }
            }
            if line.contains("frame=") {
                if let Some(v) = parse_num_after(&line, "frame=") {
                    last_frame = Some(v);
                }
            }
            if line.contains("dup=") {
                if let Some(v) = parse_num_after(&line, "dup=") {
                    last_dup = Some(v);
                }
            }
        }

        let _ = child.wait();

        let frame = last_frame.unwrap_or(0);
        let dup = last_dup.unwrap_or(0);
        if frame <= 0 {
            return 1;
        }
        let ratio = 1.0f64 - ((dup as f64) / (frame as f64));
        if ratio < 0.3 {
            0
        } else if ratio < 0.7 {
            1
        } else {
            2
        }
    }
}
