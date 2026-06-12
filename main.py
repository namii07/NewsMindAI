import sys
import os

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.ui.dashboard_p2 import create_dashboard
import app.config as config

if __name__ == "__main__":
    print(f"Starting NewsMind AI Pro Phase 2 server on {config.HOST}:{config.PORT}...")
    demo = create_dashboard()
    # Launch Gradio interface
    demo.launch(
        server_name=config.HOST,
        server_port=config.PORT,
        share=False
    )
