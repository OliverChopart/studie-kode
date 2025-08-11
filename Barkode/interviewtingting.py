import whisper

# Indlæs modellen (small, medium, eller large afhængigt af din computerkraft og præcision)
model = whisper.load_model("medium")

# Angiv stien til din lydfil
audio_file = "/Users/oliverchopart/Desktop/HelleInterview.m4a"

# Kør transskription
result = model.transcribe(audio_file, language="da")  # "da" er for dansk

# Udskriv resultatet 
print("Transkription:")
print(result["text"])

# Gem resultatet i en tekstfil
with open("transcription.txt", "w", encoding="utf-8") as f:
    f.write(result["text"])
