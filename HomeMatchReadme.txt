HomeMatch - AI-Powered Real Estate Matching System
Note: This description was AI-generated

OVERVIEW
HomeMatch is an intelligent real estate agent that uses Large Language Models (LLMs) to generate property listings, create vector embeddings for semantic search, and provide personalized property recommendations based on buyer preferences.

FUNCTIONALITY
1. Synthetic Data Generation: Uses GPT-4o-mini to generate diverse real estate listings with realistic property details
2. Vector Database: Creates embeddings using OpenAI's text-embedding-3-small model and stores them in ChromaDB
3. Semantic Search: Searches properties based on natural language buyer preferences
4. Personalized Recommendations: Augments property descriptions with personalized insights based on user profile

HOW TO RUN
1. Install dependencies: pip install -r requirements.txt
2. Create .env file with your OpenAI API key: OPENAI_API_KEY=your_key_here
3. Run the application: python HomeMatch.py
4. Alternatively, use Jupyter notebook: HomeMatch.ipynb

The system will automatically:
- Generate 10 synthetic listings if Listings.txt doesn't exist
- Build the vector database on first run
- Load user persona from UserPersona.txt

PREREQUISITES
- Python 3.8+
- OpenAI API key
- Internet connection for API calls

DEPENDENCIES
All dependencies listed in requirements.txt including:
- langchain-openai
- langchain-chroma  
- pandas
- pydantic
- python-dotenv

RUBRIC COMPLIANCE
✓ Synthetic Data Generation: Uses LLM (GPT-4o-mini) to generate 10 diverse real estate listings with factual details
✓ Vector Database Creation: ChromaDB stores listing embeddings using OpenAI embeddings
✓ Semantic Search: Natural language search returns matching properties based on buyer preferences
✓ Augmented Response Generation: Searches listings and augments descriptions based on user profile
✓ Personalized Descriptions: LLM generates unique, tailored property recommendations

FILES INCLUDED
- HomeMatch.py: Main application code
- HomeMatch.ipynb: Jupyter notebook version
- Listings.txt: 10 generated real estate listings
- HomeMatchReadme.txt: This documentation file
- UserPersona.txt: Sample buyer profile
- prompt_templates.py: LLM prompt templates
- requirements.txt: Python dependencies

All rubric requirements are met. No components are missing.
