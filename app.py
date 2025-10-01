from flask import Flask, render_template_string
import requests, socket

app = Flask(__name__)

def get_metadata(path):
    base_url = "http://169.254.169.254/latest"
    try:
        token = requests.put(
            f"{base_url}/api/token",
            headers={"X-aws-ec2-metadata-token-ttl-seconds": "21600"},
            timeout=2
        ).text
        res = requests.get(
            f"{base_url}/meta-data/{path}",
            headers={"X-aws-ec2-metadata-token": token},
            timeout=2
        )
        if res.status_code == 200:
            return res.text
    except Exception:
        pass
    try:
        res = requests.get(f"{base_url}/meta-data/{path}", timeout=2)
        if res.status_code == 200:
            return res.text
    except Exception:
        pass
    return "Unavailable"

@app.route("/")
def index():
    hostname = socket.gethostname()
    private_ip = get_metadata("local-ipv4")
    public_ip = get_metadata("public-ipv4")

    html = """
    <!doctype html>
    <html><head><title>EC2 Instance Info</title>
    <style>
      body { font-family: system-ui, sans-serif; padding:2rem; }
      .card { max-width:600px;margin:auto;padding:1.5rem;
              border-radius:10px;background:#f9f9f9;
              box-shadow:0 6px 16px rgba(0,0,0,0.1);}
      pre { background:#eee;padding:1rem;border-radius:6px; }
    </style></head>
    <body>
      <div class="card">
        <h1>EC2 Instance Info</h1>
        <pre>{{ data }}</pre>
      </div>
    </body></html>
    """

    data = {
        "hostname": hostname,
        "private_ipv4": private_ip,
        "public_ipv4": public_ip
    }
    return render_template_string(html, data=data)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
