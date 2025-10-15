from langchain_google_genai import ChatGoogleGenerativeAI
import dotenv
import os
dotenv.load_dotenv()
llm = ChatGoogleGenerativeAI(
    model="models/gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)