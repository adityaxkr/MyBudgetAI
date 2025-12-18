from huggingface_hub import InferenceClient
import os
# Initialize Hugging Face API key
HUGGINGFACE_API_KEY = os.getenv("HF_TOKEN")

def get_ai_response(question, context=None):
    try:
        # Initialize the client with API key and zephyr-7b-beta model
        client = InferenceClient(
            "HuggingFaceH4/zephyr-7b-beta",
            token=HUGGINGFACE_API_KEY
        )
        
        # Prepare the prompt with context if available
        if context:
            prompt = f"""<|system|>
You are a helpful financial assistant. Provide clear, practical advice based on the user's financial context.
</s>
<|user|>
Context: {context}

Question: {question}
</s>
<|assistant|>"""
        else:
            prompt = f"""<|system|>
You are a helpful financial assistant. Provide clear, practical advice about personal finance and budgeting.
</s>
<|user|>
{question}
</s>
<|assistant|>"""
            
        # Get response from the model
        response = client.text_generation(
            prompt,
            max_new_tokens=256,
            temperature=0.7,
            repetition_penalty=1.2,
        )
        
        return response
        
    except Exception as e:
        return f"I apologize, but I encountered an error: {str(e)}. Please try again." 