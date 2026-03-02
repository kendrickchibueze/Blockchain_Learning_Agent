import asyncio
import os
import json 
from copilot import CopilotClient 

import utils.transport
import utils.session
async def run_gradpath_startup_engine(discipline: str):
    # Initialize the Client
    client = CopilotClient()
    await client.start()

    # Create a session (Improved instructions for clarity)
    session = await client.create_session({
        "model": "claude-3.5-sonnet", 
        "instructions": f"""
        You are the GradPath AI Backend. Your goal is to help students get assistantships.
        
        TASKS:
        1. SEARCH: Find recent LinkedIn posts from professors offering {discipline} assistantships.
        2. MATCH: Analyze the LinkedIn post content to identify required skills.
        3. DRAFT: Create a cold email draft for a student to send to the professor.
        
        OUTPUT FORMAT:
        Return a strict JSON list of objects. Each object must have:
        - "professor_name"
        - "university"
        - "linkedin_post_url"
        - "assistantship_type"
        - "generated_email_draft"
        """
    })

    # Run the query (Specific prompt for the AI)
    result = await session.send_and_wait({
        "prompt": f"Search for LinkedIn posts regarding {discipline} assistantships, analyze them, and draft emails for each."
    })
    
    # Close client
    await client.stop()
    
    # Return the text content
    return result.data.content

# --- 4. EXECUTION ---
if __name__ == "__main__":
    result = asyncio.run(run_gradpath_startup_engine("Machine Learning"))
    print(result)