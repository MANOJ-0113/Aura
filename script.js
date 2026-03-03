document.addEventListener("DOMContentLoaded", () => {
    const messagesContainer = document.getElementById("chat-messages");
    const userInput = document.getElementById("user-input");
    const sendButton = document.getElementById("send-button");

    const appendMessage = (text, sender) => {
        const message = document.createElement("div");
        message.className = `message ${sender}`;
        message.textContent = text;
        messagesContainer.appendChild(message);
        messagesContainer.scrollTop = messagesContainer.scrollHeight; // Auto-scroll
    };

    const sendMessage = () => {
        const userMessage = userInput.value.trim();
        if (!userMessage) return;
        appendMessage(userMessage, "user");
        userInput.value = "";

        // Send the message to the server
        fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: userMessage })
        })
            .then(response => response.json())
            .then(data => {
                appendMessage(data.reply, "bot");
            })
            .catch(error => {
                console.error("Error:", error);
                appendMessage("Sorry, I couldn't process your request.", "bot");
            });
    };

    sendButton.addEventListener("click", sendMessage);
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });
});
