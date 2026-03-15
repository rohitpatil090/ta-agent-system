"""
TA Agent System — Quick Start Runner
Run: python run.py
"""

import os, sys, subprocess, webbrowser, time

def main():
    print("""
╔══════════════════════════════════════════════════════════╗
║          TA AGENT SYSTEM v2.0 — STARTUP                 ║
║   12 Agents | All Markets | Master Orchestrator          ║
╚══════════════════════════════════════════════════════════╝
    """)

    # Check env
    if not os.path.exists(".env"):
        print("[!] No .env found. Copying from .env.example...")
        import shutil; shutil.copy(".env.example", ".env")
        print("    → Edit .env and add your ANTHROPIC_API_KEY\n")

    print("[1] Starting FastAPI scanner on http://localhost:8000")
    print("[2] Open dashboard/index.html in your browser")
    print("[3] Run scan from the dashboard or curl the API\n")
    print("Example API call:")
    print('  curl -X POST http://localhost:8000/scan \\')
    print('    -H "Content-Type: application/json" \\')
    print('    -d \'{"market":"NSE","symbols":["RELIANCE","TCS","INFY"],"mode":"hierarchical"}\'\n')
    print("─" * 58)
    print("Starting server... (Ctrl+C to stop)")
    print("─" * 58 + "\n")

    try:
        subprocess.run(
            [sys.executable, "-m", "uvicorn", "scanner.main:app",
             "--host", "0.0.0.0", "--port", "8000", "--reload"],
            check=True
        )
    except KeyboardInterrupt:
        print("\n[✓] Server stopped.")
    except FileNotFoundError:
        print("[!] uvicorn not found. Install with: pip install uvicorn")

if __name__ == "__main__":
    main()
