 async function sendMessage() {

    const input = document.getElementById("user-input");
    const chatBox = document.getElementById("chat-box");

    const message = input.value.trim();

    if (!message) {
        return;
    }

    // Show user's message
    const userMessage = document.createElement("div");
    userMessage.className = "message user-message";

    userMessage.innerHTML = `
        <strong>You:</strong>
        <p>${message}</p>
    `;

    chatBox.appendChild(userMessage);

    // Clear input
    input.value = "";

    // Scroll to bottom
    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        const data = await response.json();

        // Show AI response
        const botMessage = document.createElement("div");
        botMessage.className = "message bot-message";

        botMessage.innerHTML = `
            <strong>🌾 Farmer AI:</strong>
            <p>${data.reply || "Sorry, I couldn't generate a response."}</p>
        `;

        chatBox.appendChild(botMessage);

        // Scroll to bottom
        chatBox.scrollTop = chatBox.scrollHeight;

    } catch (error) {

        console.error("Chat Error:", error);

        const errorMessage = document.createElement("div");
        errorMessage.className = "message bot-message";

        errorMessage.innerHTML = `
            <strong>🌾 Farmer AI:</strong>
            <p>Sorry, something went wrong. Please try again.</p>
        `;

        chatBox.appendChild(errorMessage);
    }
}