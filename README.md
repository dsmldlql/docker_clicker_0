# Docker Chrome + Python Environment

## Quick Start

### 1. Start the container
```bash
docker-compose up -d
```

### 2. Access the browser visually

**Option A: Browser (noVNC)** - Recommended
- Open: http://localhost:6901
- No password required

**Option B: VNC Client**
- Connect to: `localhost:5900`
- No password required

### 3. Run Python scripts

**Option A: Execute from host**
```bash
docker exec -it chrome_python python3 /home/scripts/your_script.py
```

**Option B: Interactive shell**
```bash
docker exec -it chrome_python bash
# Then inside container:
python3 /home/scripts/your_script.py
```

**Option C: Copy script and run**
```bash
# Place your .py files in ./scripts folder
# They will be automatically available in /home/scripts/
```

### 4. Stop the container
```bash
docker-compose down
```

## Structure

- `./scripts` - Mount point for your Python scripts (inside: `/home/scripts`)
- `./downloads` - Browser downloads folder (inside: `/home/downloads`)

## Example

```bash
# Start container
docker-compose up -d

# Wait 15 seconds for desktop to initialize
sleep 15

# Open browser: http://localhost:6901
# You'll see full Ubuntu desktop with Chrome browser

# Run Python script
docker exec -it chrome_python python3 /home/scripts/example.py
```

## Notes

- Full Ubuntu desktop with Chrome browser
- Python 3 is pre-installed
- Downloads are saved to `./downloads` folder on your host
- You can install additional packages inside the container
