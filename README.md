# Claude Webhook Queue Runner

A local CLI and Webhook server designed to queue up and automatically run tasks when your rate limit resets, preventing wasted hours at night. It reads commands from a `queue.md` file, checks off completed tasks, and offers an "auto-approve" capability to handle interactive prompts automatically.

## Setup
1. Ensure you have Python 3 installed.
2. Initialize the environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

## Adding Tasks to the Queue
Add tasks to `queue.md` like so:
```markdown
# Command Queue
- [ ] echo "Command 1"
- [ ] gsd do-this
- [ ] gsd do-that
```
The program will automatically find the first task marked with `- [ ]`, execute it, and update it to `- [x]`.

## Usage
Activate the virtual environment: `source venv/bin/activate`

### 1. Run the CLI explicitly
Process the next command in the queue right now:
```bash
python main.py run
```
To run it with **Auto-approve** (automatically answering `y` or `Enter` to interactive prompts):
```bash
python main.py run --auto-approve
```

### 2. Run the Webhook Server
Start a local server to listen for webhook triggers:
```bash
python main.py server --port 8000
```
Trigger the queue runner via an HTTP POST request:
```bash
curl -X POST http://localhost:8000/webhook/trigger
```
Send an auto-approve flag in the JSON body:
```bash
curl -X POST http://localhost:8000/webhook/trigger -H "Content-Type: application/json" -d '{"auto_approve": true}'
```

### Making the Webhook Public
To receive triggers from the internet (e.g. from an email parser, IFTTT, Zapier, or Claude limits API), you can expose your local port 8000 securely using **ngrok**:
```bash
brew install ngrok # if not installed
ngrok http 8000
```
Copy the Forwarding URL `https://your-ngrok-url.ngrok-free.app/webhook/trigger` and paste it wherever you configure the rate-limit webhook.
