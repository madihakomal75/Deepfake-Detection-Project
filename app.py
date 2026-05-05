import torch
import librosa
import io
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse
from transformers import AutoModelForAudioClassification, AutoFeatureExtractor, AutoConfig

# 1. Initialize the App
app = FastAPI()

# 2. Load the 'Shrunk Brain' (Quantized Model)
model_path = "./quantized_model.pt"
config_path = "./model_config"
extractor_path = "./feature_extractor_config"

feature_extractor = AutoFeatureExtractor.from_pretrained(extractor_path)
config = AutoConfig.from_pretrained(config_path)
model = AutoModelForAudioClassification.from_config(config)

model = torch.quantization.quantize_dynamic(
    model, 
    {torch.nn.Linear}, 
    dtype=torch.qint8
)

# Load the saved weights into the brain
model.load_state_dict(torch.load(model_path, map_location=torch.device('cpu')))
model.eval()

# 3. The Beautiful UI (HTML + CSS)
HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Voice-Guard AI</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
            color: #333;
        }
        .container {
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
            text-align: center;
            width: 400px;
        }
        h1 { color: #4a5568; margin-bottom: 0.5rem; }
        p { color: #718096; margin-bottom: 1.5rem; font-size: 0.9rem; }
        .upload-btn {
            background: #667eea;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            transition: background 0.3s;
        }
        .upload-btn:hover { background: #5a67d8; }
        input[type="file"] { margin-bottom: 1rem; }
        .footer { margin-top: 2rem; font-size: 0.7rem; color: #a0aec0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Voice-Guard AI</h1>
        <p>Upload a .wav file to detect AI-generated Deepfakes</p>
        <form action="/detect" method="post" enctype="multipart/form-data">
            <input type="file" name="file" accept=".wav" required><br>
            <button type="submit" class="upload-btn">Verify Authenticity</button>
        </form>
        <div class="footer">Powered by Wav2Vec2 & MLOps Pipeline</div>
    </div>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_CONTENT

@app.post("/detect", response_class=HTMLResponse)
async def detect_voice(file: UploadFile = File(...)):
    # Read and process the audio
    contents = await file.read()
    audio_data, _ = librosa.load(io.BytesIO(contents), sr=16000)
    
    # Brain Inference
    inputs = feature_extractor(audio_data, sampling_rate=16000, return_tensors="pt")
    with torch.no_grad():
        logits = model(**inputs).logits
    
    prediction = torch.argmax(logits, dim=-1).item()
    result = "REAL" if prediction == 0 else "FAKE"
    color = "#38a169" if result == "REAL" else "#e53e3e"

    # Return the Result Page
    return f"""
    <html>
        <body style="font-family: sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; background: #f7fafc;">
            <div style="background: white; padding: 3rem; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center;">
                <h2 style="color: #4a5568;">Detection Result</h2>
                <h1 style="color: {color}; font-size: 3rem;">{result}</h1>
                <a href="/" style="text-decoration: none; color: #667eea;">← Verify another file</a>
            </div>
        </body>
    </html>
    """