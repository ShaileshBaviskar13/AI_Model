import os
import google.generativeai as genai

# Load key directly
with open("gemini_api_key.txt") as f:
    api_key = f.read().strip()
    
genai.configure(api_key=api_key)

print("Listing models...")
available_models = []
try:
    for m in genai.list_models():
        print(f"Model: {m.name}, Methods: {m.supported_generation_methods}")
        if 'generateContent' in m.supported_generation_methods:
            available_models.append(m.name)
            
    print(f"\nAvailable generation models: {available_models}")
    
    if available_models:
        model_name = available_models[0].replace('models/', '')
        print(f"\nTrying to generate content with {model_name}...")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Hello")
        print("Success! Response:", response.text)
    else:
        print("No generation models found.")
except Exception as e:
    print(f"ERROR: {e}")
