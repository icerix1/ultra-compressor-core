import webview
import sys

def main():
    if len(sys.argv) < 2:
        print("Error: Se necesita URL de YouTube")
        return
    
    url = sys.argv[1]
    
    # Extraer ID del video
    video_id = None
    if "youtube.com/watch?v=" in url:
        video_id = url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        video_id = url.split("youtu.be/")[1].split("?")[0]
    
    if not video_id:
        print("Error: URL de YouTube no válida")
        return
    
    # HTML con YouTube embebido
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            html, body {{ 
                margin: 0; 
                padding: 0; 
                overflow: auto; 
                background: #000; 
                width: 100%;
                height: 100%;
            }}
            .container {{
                width: 100%;
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: flex-start;
                background: #000;
                padding: 20px 0;
                box-sizing: border-box;
            }}
            .video-wrapper {{
                position: relative;
                width: 854px;
                height: 480px;
                background: #000;
                border: 2px solid #333;
            }}
            iframe {{ 
                width: 100%; 
                height: 100%; 
                border: none; 
                display: block;
            }}
            ::-webkit-scrollbar {{
                width: 12px;
            }}
            ::-webkit-scrollbar-track {{
                background: #222;
            }}
            ::-webkit-scrollbar-thumb {{
                background: #555;
                border-radius: 6px;
            }}
            ::-webkit-scrollbar-thumb:hover {{
                background: #777;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="video-wrapper">
                <iframe src="https://www.youtube.com/embed/{video_id}?autoplay=1&rel=0&modestbranding=1" 
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                        allowfullscreen>
                </iframe>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Crear ventana webview
    window = webview.create_window(
        'YouTube Player',
        html=html,
        width=800,
        height=500,
        resizable=True,
        on_top=False
    )
    
    # Iniciar webview
    webview.start()

if __name__ == '__main__':
    main()
