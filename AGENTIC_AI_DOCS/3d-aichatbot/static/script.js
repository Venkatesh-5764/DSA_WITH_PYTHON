const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const chatForm = document.getElementById("chatForm");
const sendButton = document.getElementById("sendButton");

const orb = document.getElementById("orb");
const orbContainer = document.getElementById("orbContainer");
const statusText = document.getElementById("status");

const speakButton = document.getElementById("speakButton");
const clearButton = document.getElementById("clearButton");

let history = [];
let lastResponse = "";
let isGenerating = false;


function addMessage(text, type) {
    const message = document.createElement("div");

    message.className = `message ${type}`;
    message.textContent = text;

    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;

    return message;
}


function setThinking(thinking) {
    isGenerating = thinking;

    orb.classList.toggle("thinking", thinking);

    statusText.textContent = thinking
        ? "● AI is thinking..."
        : "● AI Ready";

    sendButton.disabled = thinking;
    userInput.disabled = thinking;
}


async function sendMessage(event) {
    event.preventDefault();

    if (isGenerating) {
        return;
    }

    const text = userInput.value.trim();

    if (!text) {
        return;
    }

    userInput.value = "";

    addMessage(text, "user");

    const botMessage = addMessage("", "bot");

    const messages = [
        ...history.slice(-19),
        {
            role: "user",
            content: text
        }
    ];

    setThinking(true);

    let completed = false;

    try {
        const response = await fetch("/chat", {
            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                messages: messages
            })
        });

        if (!response.ok) {
            throw new Error(
                `Server returned ${response.status}`
            );
        }

        if (!response.body) {
            throw new Error("Streaming is unavailable");
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        let fullResponse = "";

        while (true) {
            const { value, done } = await reader.read();

            if (done) {
                break;
            }

            const chunk = decoder.decode(value, {
                stream: true
            });

            fullResponse += chunk;

            botMessage.textContent = fullResponse;

            chatBox.scrollTop = chatBox.scrollHeight;
        }

        fullResponse += decoder.decode();

        botMessage.textContent = fullResponse;

        lastResponse = fullResponse;

        if (!fullResponse.trim()) {
            throw new Error("Empty response from model");
        }

        if (
            fullResponse.includes("[Error:") ||
            fullResponse.includes("[Model error:") ||
            fullResponse.includes("[Ollama returned HTTP") ||
            fullResponse.includes("[Error:")
        ) {
            throw new Error(fullResponse);
        }

        history = [
            ...messages,
            {
                role: "assistant",
                content: fullResponse
            }
        ].slice(-20);

        completed = true;

    } catch (error) {
        botMessage.textContent =
            "Unable to generate response: " + error.message;

    } finally {
        setThinking(false);

        if (completed) {
            statusText.textContent = "● Response complete";
        }

        userInput.disabled = false;
        userInput.focus();
    }
}


chatForm.addEventListener("submit", sendMessage);


orbContainer.addEventListener("mousemove", (event) => {
    const rect = orbContainer.getBoundingClientRect();

    const x = (
        event.clientX - rect.left
    ) / rect.width - 0.5;

    const y = (
        event.clientY - rect.top
    ) / rect.height - 0.5;

    orb.style.transform =
        `rotateY(${x * 40}deg)
         rotateX(${-y * 40}deg)`;
});


orbContainer.addEventListener("mouseleave", () => {
    orb.style.transform =
        "rotateY(0deg) rotateX(0deg)";
});


speakButton.addEventListener("click", () => {
    if (!lastResponse) {
        return;
    }

    if (!("speechSynthesis" in window)) {
        alert("Speech synthesis is not supported.");
        return;
    }

    window.speechSynthesis.cancel();

    const speech = new SpeechSynthesisUtterance(
        lastResponse
    );

    speech.rate = 1;
    speech.pitch = 1;

    window.speechSynthesis.speak(speech);
});


clearButton.addEventListener("click", () => {
    if (isGenerating) {
        return;
    }

    history = [];
    lastResponse = "";

    window.speechSynthesis?.cancel();

    chatBox.innerHTML = "";

    addMessage(
        "Conversation cleared. How can I help?",
        "bot"
    );

    statusText.textContent = "● AI Ready";
});