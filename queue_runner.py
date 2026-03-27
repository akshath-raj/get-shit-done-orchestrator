import os
import re
import sys
import pexpect
import subprocess

QUEUE_FILE = "queue.md"

def run_command(command: str, auto_approve: bool = False):
    """
    Executes a shell command. If auto_approve is True, it uses pexpect
    to automatically answer 'y' or 'Enter' to standard interactive prompts.
    """
    if not auto_approve:
        print(f"Running command: {command}")
        result = subprocess.run(command, shell=True)
        if result.returncode != 0:
            raise Exception(f"Command failed with exit code {result.returncode}")
        return

    print(f"Running command with auto-approve: {command}")
    # Spawn bash to run the command
    child = pexpect.spawn(f"/bin/bash -c \"{command}\"", encoding='utf-8')
    
    while True:
        try:
            # Look for common prompt indicators, or EOF
            index = child.expect([
                r'(?i)\[y/n\]',
                r'(?i)\(y/n\)',
                r'(?i)yes/no',
                r'\?\s*',
                r':\s*',
                pexpect.EOF,
                pexpect.TIMEOUT
            ], timeout=2)

            # Print output so far
            sys.stdout.write(child.before)
            if child.match and isinstance(child.match, re.Match):
                sys.stdout.write(child.match.group(0))
            sys.stdout.flush()

            if index == 5: # EOF
                break
            elif index == 6: # TIMEOUT
                # Just loop and continue waiting
                continue
            elif index in (0, 1, 2): # y/n questions
                print(" -> [Auto-approving with 'y']")
                child.sendline('y')
            elif index in (3, 4): # general prompts ending in ? or :
                print(" -> [Auto-approving with 'Enter']")
                child.sendline('')
        except pexpect.EOF:
            sys.stdout.write(child.before)
            break
        except Exception as e:
            print(f"Exception during execution: {e}")
            break

    child.close()
    if child.exitstatus is not None and child.exitstatus != 0:
        raise Exception(f"Command failed with exit code {child.exitstatus}")

def process_next_task(auto_approve: bool = False) -> str:
    """
    Reads the queue.md, finds the first incomplete task, executes it,
    and updates the markdown file to mark it as complete.
    Returns the task executed or None if queue is empty.
    """
    if not os.path.exists(QUEUE_FILE):
        print(f"{QUEUE_FILE} not found.")
        return None

    with open(QUEUE_FILE, "r") as f:
        lines = f.readlines()

    task_to_run = None
    task_index = -1

    # Find the first uncompleted task
    for i, line in enumerate(lines):
        match = re.match(r'^(\s*-\s*)\[\s*\]\s*(.*)$', line)
        if match:
            prefix = match.group(1)
            command = match.group(2).strip()
            # support markdown backticks around command
            if command.startswith("`") and command.endswith("`"):
                 command = command[1:-1]
            task_to_run = command
            task_index = i
            break

    if not task_to_run:
        print("No pending tasks in the queue.")
        return None

    # Execute the command
    try:
        run_command(task_to_run, auto_approve=auto_approve)
    except Exception as e:
        print(f"Task execution failed: {e}")
        return None

    # Update the markdown checklist
    lines[task_index] = lines[task_index].replace("[ ]", "[x]", 1)
    with open(QUEUE_FILE, "w") as f:
        f.writelines(lines)

    print(f"Successfully processed task: {task_to_run}")
    return task_to_run

if __name__ == "__main__":
    process_next_task()
