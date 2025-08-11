import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

import sys
from dotenv import load_dotenv
got_dotenv = load_dotenv()
logger.warning(f"Loading environment variables from .env file: {got_dotenv}")

from langchain_core.prompts import PromptTemplate
from langchain_openai import OpenAI, OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain.vectorstores.base import VectorStoreRetriever
# from langchain.chains import ConversationChain
from langchain.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

import prompt_templates as pt
import pandas as pd

from langchain.chains import (
    create_history_aware_retriever,
    create_retrieval_chain,
)

# from langchain.document_loaders.csv_loader import CSVLoader
from langchain_community.document_loaders import CSVLoader
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel
from pathlib import Path

class Config:
    listings_file = Path("./Listings.txt")
    persona_file = Path("./UserPersona.txt")
    persistent_directory = Path("./chroma_store")
    collection_name = "real_estate_listings"

class Listing(BaseModel):
    """Model representing a real estate listing."""
    neighborhood: str
    price: int
    bedrooms: int
    bathrooms: int
    housesize: int  # in sqft
    description: str
    neighborhood_description: str

class ListingsDataset(BaseModel):
    """Model representing a collection of real estate listings."""
    listings: list[Listing]

def generate_listings(N:int=10)->pd.DataFrame:
    """Generate N synthetic real estate listings."""
    assert 0<N<100
    parser = PydanticOutputParser(pydantic_object=ListingsDataset)
    llm = OpenAI(model="gpt-4o-mini", temperature=0.7, max_tokens=N*300)
    template = PromptTemplate.from_template(pt.listings, partial_variables={"format_instructions": parser.get_format_instructions()})
    prompt = template.format(N=N, format_instructions=parser.get_format_instructions())
    output = llm.invoke(prompt)
    dataset = parser.parse(output)
    df = pd.DataFrame(listing.model_dump() for listing in dataset.listings)
    return df

def rebuild_listings_store()->Chroma:
    csv_loader = CSVLoader(file_path=str(Config.listings_file))
    listings = csv_loader.load()
    logger.info(f"Loaded {len(listings)} documents from file: {Config.listings_file}")
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", chunk_size=1)
    vector_store = Chroma.from_documents(
        listings, 
        embeddings, 
        collection_name=Config.collection_name, 
        persist_directory=str(Config.persistent_directory)
    )
    return vector_store

def get_listings_retriever()->VectorStoreRetriever:
    """Load the vector store for retrieving listings."""
    # Assuming the vector store is already set up and indexed
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small", chunk_size=1)
    db = Chroma(
        collection_name=Config.collection_name,
        embedding_function=embeddings,
        persist_directory=str(Config.persistent_directory)
    )
    return db.as_retriever()

class HomeMatchAgent():
    """A class to match users with their ideal homes using a language model."""

    def __init__(self):
        self.llm = OpenAI(model="gpt-4o-mini", temperature=0.7, max_tokens=2000)
        self.retriever = get_listings_retriever()
        # Configure retriever to get more diverse results
        self.retriever.search_kwargs = {"k": 3}  # Limit to 3 results to avoid duplicates
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            input_key="question",
            output_key="answer"
        )
        
        # Create the prompt template
        self.prompt_template = PromptTemplate(
            template=pt.clerk,
            input_variables=["context", "question", "chat_history"],
            partial_variables={"persona": Config.persona_file.read_text()}
        )
        
        # Use ConversationalRetrievalChain with proper configuration
        self.chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=self.memory,
            combine_docs_chain_kwargs={"prompt": self.prompt_template},
            return_source_documents=True,
            verbose=True
        )

    def run_loop(self, single_shot_input: str | None = None):
        """Run the main loop for interacting with the user."""
        print("Welcome to HomeMatch! Type 'exit' to quit.")
        while True:
            if single_shot_input:
                print(f"🧔🏻‍♀️ You: {single_shot_input}")
                user_input = single_shot_input
            else:
                user_input = input("🧔🏻‍♀️ You: ")
            
            if user_input.lower() in ["exit", "quit", "q", "bye", ""]:
                print("Goodbye!")
                break
                
            try:
                response = self.chain.invoke({"question": user_input})
                
                # Handle different response formats
                if isinstance(response, dict):
                    if 'answer' in response:
                        answer = response['answer']
                    elif 'result' in response:
                        answer = response['result']
                    else:
                        answer = str(response)
                else:
                    answer = str(response)
                    
                print(f"🤖 HomeMatch: {answer}")
                
            except Exception as e:
                print(f"🤖 HomeMatch: Sorry, I encountered an error: {e}")
                print("Please try asking your question again.")

            if single_shot_input:
                break

def main():
    """Main function to run the HomeMatch agent."""
    if not Config.listings_file.exists():
        print(f"Generating {Config.listings_file} with synthetic data...")
        listings = generate_listings(10)
        listings.to_csv(Config.listings_file, index=False)
    if not Config.persistent_directory.exists():
        print("Rebuilding listings store...")
        rebuild_listings_store()
    
    agent = HomeMatchAgent()
    
    # Check if a question was passed as command line argument
    if len(sys.argv) > 1:
        # Join all arguments after the first one to form the question
        question = ' '.join(sys.argv[1:])
        agent.run_loop(single_shot_input=question)
    else:
        agent.run_loop()

if __name__ == "__main__":
    main()