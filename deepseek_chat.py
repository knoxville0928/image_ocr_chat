import requests
import json
import os
from typing import List, Dict, Optional

# 在这里设置你的DeepSeek API密钥
DEEPSEEK_API_KEY = "sk-ff020a15ad7a4f2c99211edf144543e2"

class DeepSeekChat:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize DeepSeek chat client
        
        Args:
            api_key: Your DeepSeek API key. If not provided, it will use the hardcoded API key
        """
        self.api_key = api_key or DEEPSEEK_API_KEY
        if not self.api_key:
            raise ValueError("API key is required. Please provide it or set DEEPSEEK_API_KEY variable.")
        
        self.base_url = "https://api.deepseek.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.messages: List[Dict[str, str]] = []
    
    def chat(self, prompt: str, model: str = "deepseek-chat", **kwargs) -> str:
        """
        Have a conversation with DeepSeek
        
        Args:
            prompt: The user's message
            model: The model to use (default: deepseek-chat)
            **kwargs: Additional parameters for the API call
            
        Returns:
            The model's response
        """
        # Add user message to conversation history
        self.messages.append({"role": "user", "content": prompt})
        
        # Prepare the request payload
        payload = {
            "model": model,
            "messages": self.messages,
            **kwargs
        }
        
        # Make the API call
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=self.headers,
            data=json.dumps(payload)
        )
        
        # Handle API response
        if response.status_code == 200:
            result = response.json()
            assistant_message = result["choices"][0]["message"]["content"]
            # Add assistant message to conversation history
            self.messages.append({"role": "assistant", "content": assistant_message})
            return assistant_message
        else:
            raise Exception(f"API request failed with status code {response.status_code}: {response.text}")
    
    def clear_history(self):
        """Clear the conversation history"""
        self.messages = []
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get the current conversation history"""
        return self.messages.copy()

def main():
    """Example usage of the DeepSeekChat class"""
    try:
        # Initialize the chat client
        chat = DeepSeekChat()
        
        print("DeepSeek Chat (type 'quit' to exit, 'clear' to clear history)")
        print("-" * 50)
        
        while True:
            # Get user input
            user_input = input("\nYou: ")
            
            # Check for special commands
            if user_input.lower() == 'quit':
                break
            elif user_input.lower() == 'clear':
                chat.clear_history()
                print("History cleared.")
                continue
            elif user_input.lower() == 'history':
                print("Conversation history:")
                for msg in chat.get_history():
                    print(f"{msg['role']}: {msg['content']}")
                continue
            
            # Get response from DeepSeek
            try:
                response = chat.chat(user_input)
                print(f"DeepSeek: {response}")
            except Exception as e:
                print(f"Error: {e}")
                
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set your DEEPSEEK_API_KEY environment variable or pass it to the DeepSeekChat constructor.")
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
