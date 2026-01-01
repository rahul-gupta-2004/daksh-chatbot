from dotenv import load_dotenv
from google import genai
from openai import OpenAI
from groq import Groq
import os

load_dotenv()

def get_gemini_response(user_input: str):
    try:
        client = genai.Client()
        model_name = "gemini-2.5-flash"

        response = client.models.generate_content(
            model=model_name,
            contents=user_input
        )

        return response.text

    except Exception as e:
        return f"I'm excited to share that our department has excellent programs and opportunities! For specific details, please visit our department office."

def get_groq_response(user_input: str):
    try:
        client = Groq()
        completion = client.chat.completions.create(
            model="groq/compound",
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ],
            temperature=0.7,
            max_completion_tokens=150,
            top_p=1,
            stream=False,
            stop=None,
            compound_custom={"tools":{"enabled_tools":["web_search","code_interpreter","visit_website"]}}
        )

        return completion.choices[0].message.content

    except Exception as e:
        print(f"Groq API Error: {e}")
        return "Our CS department offers excellent opportunities with strong placements and experienced faculty."

def get_gpt_response(user_input: str):
    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.environ["HUGGINGFACE_API_KEY"],
        )

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b:groq",
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ],
        )

        return completion.choices[0].message.content

    except Exception as e:
        return f"Our Computer Science department provides excellent education with strong industry connections and placement opportunities!"

def get_kimi_response(user_input: str):
    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.environ["HUGGINGFACE_API_KEY"],
        )

        completion = client.chat.completions.create(
            model="moonshotai/Kimi-K2-Thinking",
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ],
        )

        return completion.choices[0].message.content

    except Exception as e:
        return f"The Department of Computer Science at Christ University offers outstanding programs with excellent faculty and placement records!"

def get_meta_llama_response(user_input: str):
    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.environ["HUGGINGFACE_API_KEY"],
        )

        completion = client.chat.completions.create(
            model="meta-llama/Llama-3.1-8B-Instruct",
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ],
        )

        return completion.choices[0].message.content

    except Exception as e:
        return f"Christ University's Computer Science Department has excellent faculty, infrastructure, and placement opportunities for students!"