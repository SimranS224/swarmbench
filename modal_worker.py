"""Private fixed workload. No web endpoint, user code, or unreviewed prompts."""
import modal

app = modal.App('swarmbench-audit')
image = modal.Image.debian_slim(python_version='3.12').add_local_python_source('replay')

@app.function(image=image,cpu=1,memory=1024,timeout=120,max_containers=1,retries=0)
def audit(data):
    from replay import replay
    return replay(data)
