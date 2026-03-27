import typer
import uvicorn
from fastapi import FastAPI, BackgroundTasks, Request
from pydantic import BaseModel
from typing import Optional
import queue_runner

# Initialize Typer CLI and FastAPI app
app = FastAPI(title="Claude Webhook Queue Runner", description="Webhook to trigger local CLI commands from queue")
cli = typer.Typer()

class WebhookPayload(BaseModel):
    auto_approve: Optional[bool] = False
    
def background_runner(auto_approve: bool):
    try:
        queue_runner.process_next_task(auto_approve=auto_approve)
    except Exception as e:
        print(f"Background task exception: {e}")

@app.post("/webhook/trigger")
async def trigger_webhook(request: Request, background_tasks: BackgroundTasks):
    # Try to parse JSON body if provided, fallback to default false
    auto_approve = False
    try:
        body = await request.json()
        if body and body.get("auto_approve"):
            auto_approve = True
    except Exception:
        # Request might not have a JSON body, perfectly fine
        pass
        
    print(f"Received webhook trigger. Auto Approve: {auto_approve}")
    background_tasks.add_task(background_runner, auto_approve)
    return {"status": "Task queued for background execution", "auto_approve": auto_approve}

@cli.command()
def run(auto_approve: bool = typer.Option(False, "--auto-approve", help="Automatically accept interactive prompts (e.g., [y/N]) via pexpect.")):
    """
    Process the next task in the queue immediately.
    """
    print(f"Starting CLI run. Auto_approve: {auto_approve}")
    queue_runner.process_next_task(auto_approve=auto_approve)

@cli.command()
def server(port: int = 8000, host: str = "0.0.0.0"):
    """
    Start the Webhook server to listen for incoming triggers.
    """
    print(f"Starting Webhook Server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)

if __name__ == "__main__":
    app_run = cli()
