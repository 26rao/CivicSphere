def chatbot_response(query):
    query = query.lower().strip()

    # 🔹 Complaint related
    if "complaint" in query or "issue" in query or "problem" in query:
        return "You can submit a complaint using the complaint form on the homepage."

    if "how to raise" in query or "how to submit" in query:
        return "Go to the complaint form, enter description, upload image (optional), and click submit."

    if "what complaints" in query or "types of complaints" in query:
        return "You can raise complaints related to water, electricity, garbage, infrastructure, etc."

    # 🔹 Status related
    if "status" in query or "track" in query:
        return "You can track complaint status in the dashboard section."

    if "pending" in query:
        return "Pending means your complaint is not yet resolved."

    if "resolved" in query or "completed" in query:
        return "Resolved means your complaint has been successfully handled."

    # 🔹 Duplicate related
    if "duplicate" in query or "same complaint" in query:
        return "The system automatically detects duplicate complaints using AI and notifies you."

    # 🔹 Image related
    if "image" in query or "photo" in query or "upload" in query:
        return "You can upload an image while submitting a complaint. The system validates it automatically."

    if "invalid image" in query:
        return "Please upload a clear and relevant image related to your complaint."

    # 🔹 Technician / Work order
    if "technician" in query or "who will fix" in query:
        return "A technician is automatically assigned based on your complaint category."

    if "work order" in query:
        return "A work order is generated automatically with instructions for the technician."

    # 🔹 Login / User
    if "login" in query or "sign in" in query:
        return "Use your registered credentials to log in."

    if "register" in query or "signup" in query:
        return "You can register using your email and basic details."

    # 🔹 General system info
    if "what is this" in query or "about system" in query:
        return "This is an AI-based civic complaint management system that automates complaint handling."

    if "features" in query:
        return "Key features include complaint classification, duplicate detection, image validation, and automated technician assignment."

    # 🔹 Help / fallback
    if "help" in query:
        return "You can ask about complaints, status, duplicate detection, or system features."

    # 🔹 Default fallback
    return "Sorry, I didn't understand that. Try asking about complaints, status, or system features."