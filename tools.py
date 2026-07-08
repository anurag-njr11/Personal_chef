import os
from dotenv import load_dotenv
from tavily import TavilyClient
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel
from langchain.messages import AIMessage, HumanMessage, SystemMessage
import langgraph
from model import Recipe


load_dotenv()
tavily_key = os.getenv('TAVILY_API_KEY')
tavily_client = TavilyClient(api_key=tavily_key)

@tool
def search_tool(query):
    '''Search the internet for given query and return relevant information.'''
    results = tavily_client.search(query)
    return results


model = ChatGoogleGenerativeAI(model = 'gemini-2.5-flash-lite',)

recipe_agent = create_agent(model=model,
                    system_prompt='You are a really good chef who can cook anything from the materials provided to you. You excel at maing best out of the leftover food in the kitchen.',
                    tools = [search_tool],
                    response_format=Recipe,
                     )
chat_agent = create_agent(model=model,
                    system_prompt='You are a really good chef who can cook anything from the materials provided to you. You excel at maing best out of the leftover food in the kitchen.',
                    tools = [search_tool],
                    checkpointer=InMemorySaver(),
                     )

config = {'configurable':{'thread_id':'1'}}

user = input('''Hi I am a MasterChef. 
Just tell me the leftover ingredients you have and
I will tell you how you can make a tasty dish out of it
             
''')
if user:
        response = recipe_agent.invoke(
            {'messages':[HumanMessage(content=user)]},
                                
                                )
        recipe = response["structured_response"]
        ingredients_required = recipe.Ingredients_required
        time = recipe.Time
        recipe1 = recipe.recipe
        final_recipe = (f'''
Recipe is as follows:
ingredients required: {', '.join(ingredients_required)}
Time required: {time}
Procedure: \n{'\n'.join(recipe1)}

''')
        print(final_recipe)

while True:
    user1 = input('Do you have any other question?\n')
    if user1 == 'no' or user1=='n':
         break
  
    response = chat_agent.invoke({'messages':[HumanMessage(content=f"Here's the Recipe we have, now\n {final_recipe}\n{user1}")]},
                            config)
    print(response['messages'][-1].text)
    


