import db_manager

async def prepare_stateless_prompt(conversation_id: str, new_user_message: str):
    """
    Fetches the history and prepares the stateless prompt context block.
    """
    history = db_manager.get_recent_context(conversation_id, limit=15)
    
    context_block = []
    has_latest = False
    
    for msg in history:
        context_block.append({
            "role": msg["role"],
            "content": msg["content"]
        })
        # Check if the DB already has our latest message (to prevent duplication)
        if msg["content"] == new_user_message and msg["role"] == "user" and msg == history[-1]:
            has_latest = True
            
    if new_user_message and not has_latest:
        context_block.append({
            "role": "user",
            "content": new_user_message
        })
        
    return context_block
