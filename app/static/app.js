// Indian Citizen Legal Rights Assistant — Systematic Client Logic with Voice Recording & Auto-Enter

document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initComposerAutoExpand();
    initSpeechSynthesis();
    initSpeechRecognition();
});

let isSpeaking = false;
let currentUtterance = null;
let isListening = false;
let recognition = null;
let autoSpeakEnabled = false;
let silenceTimer = null;
let capturedVoiceText = "";

function initNavigation() {
    const tabs = document.querySelectorAll(".nav-tab");
    tabs.forEach(tab => {
        tab.addEventListener("click", () => {
            tabs.forEach(t => t.classList.remove("active"));
            document.querySelectorAll(".view-panel").forEach(p => p.classList.remove("active"));
            
            tab.classList.add("active");
            const targetId = tab.getAttribute("data-tab");
            const targetPanel = document.getElementById(targetId);
            if (targetPanel) targetPanel.classList.add("active");
        });
    });
}

function initComposerAutoExpand() {
    const textarea = document.getElementById("buddy-input");
    if (!textarea) return;
    textarea.addEventListener("input", function() {
        this.style.height = "auto";
        this.style.height = (this.scrollHeight) + "px";
    });
}

/* ===================================================
   VOICE RECORDING & AUTO-ENTER (SPEECH RECOGNITION)
   =================================================== */
function initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.warn("Speech Recognition API is not supported in this browser.");
        const micBtn = document.getElementById("mic-button");
        if (micBtn) micBtn.title = "Speech recognition not supported in this browser (use Chrome/Edge)";
        return;
    }

    recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-IN"; // Default Indian English

    recognition.onstart = () => {
        isListening = true;
        capturedVoiceText = "";
        const micBtn = document.getElementById("mic-button");
        const statusText = document.getElementById("composer-status-text");
        const input = document.getElementById("buddy-input");

        if (micBtn) {
            micBtn.classList.add("recording");
            micBtn.innerHTML = '<span class="recording-wave"></span><span class="mic-icon">🔴</span>';
            micBtn.title = "Recording... Click to stop & auto-send immediately";
        }
        if (statusText) {
            statusText.innerHTML = "🎙️ <strong style='color:#ef4444;'>RECORDING YOUR VOICE...</strong> Speak your legal query clearly (will auto-enter when you pause)";
        }
        if (input) {
            input.setAttribute("data-old-placeholder", input.placeholder);
            input.placeholder = "🎙️ Listening... Speak now (auto-sends when you pause)";
        }
    };

    recognition.onresult = (event) => {
        let interimTranscript = "";
        let finalTranscript = "";

        for (let i = event.resultIndex; i < event.results.length; ++i) {
            if (event.results[i].isFinal) {
                finalTranscript += event.results[i][0].transcript;
            } else {
                interimTranscript += event.results[i][0].transcript;
            }
        }

        const currentText = (finalTranscript || interimTranscript).trim();
        if (currentText) {
            capturedVoiceText = currentText;
            const input = document.getElementById("buddy-input");
            if (input) {
                input.value = currentText;
                input.style.height = "auto";
                input.style.height = (input.scrollHeight) + "px";
            }

            // Reset silence timer: auto-submit if user pauses for 1.3 seconds
            clearTimeout(silenceTimer);
            silenceTimer = setTimeout(() => {
                if (isListening && capturedVoiceText) {
                    try {
                        recognition.stop();
                    } catch (e) {}
                    stopListeningState();
                    autoSubmitRecordedQuery();
                }
            }, 1300);
        }
    };

    recognition.onerror = (event) => {
        console.error("Speech recognition error:", event.error);
        clearTimeout(silenceTimer);
        stopListeningState();
    };

    recognition.onend = () => {
        clearTimeout(silenceTimer);
        const wasRecording = isListening;
        stopListeningState();
        
        // Auto-enter if we captured voice content
        if (wasRecording && capturedVoiceText.trim().length > 0) {
            autoSubmitRecordedQuery();
        }
    };
}

function stopListeningState() {
    isListening = false;
    clearTimeout(silenceTimer);
    const micBtn = document.getElementById("mic-button");
    const statusText = document.getElementById("composer-status-text");
    const input = document.getElementById("buddy-input");

    if (micBtn) {
        micBtn.classList.remove("recording");
        micBtn.innerHTML = '<span class="mic-icon">🎙️</span>';
        micBtn.title = "Click to record voice & auto-send";
    }
    if (statusText) {
        statusText.innerHTML = "🛡️ Privacy Guard: Automatically protects your Aadhaar, PAN, phone & vehicle numbers.";
    }
    if (input) {
        input.placeholder = "Type your situation or click mic to record & auto-send...";
    }
}

function toggleVoiceInput(event) {
    if (event) event.preventDefault();
    if (!recognition) {
        alert("Speech-to-text voice input is supported in Google Chrome, Microsoft Edge, and Android mobile browsers.");
        return;
    }

    if (isListening) {
        // Stop recording and auto-submit immediately
        try {
            recognition.stop();
        } catch (e) {}
        stopListeningState();
        if (capturedVoiceText.trim().length > 0) {
            autoSubmitRecordedQuery();
        }
    } else {
        // Cancel any active bot speech before recording user
        if (isSpeaking && window.speechSynthesis) {
            window.speechSynthesis.cancel();
            isSpeaking = false;
        }
        try {
            capturedVoiceText = "";
            recognition.start();
        } catch (e) {
            console.warn("Recognition start error:", e);
        }
    }
}

function autoSubmitRecordedQuery() {
    const input = document.getElementById("buddy-input");
    if (!input) return;
    
    const query = (input.value || capturedVoiceText || "").trim();
    if (query.length > 0) {
        capturedVoiceText = "";
        const form = document.getElementById("buddy-form");
        if (form) {
            form.dispatchEvent(new Event("submit"));
        }
    }
}

/* ===================================================
   TEXT-TO-SPEECH (BOT VOICE SYNTHESIS)
   =================================================== */
function initSpeechSynthesis() {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.onvoiceschanged = () => {
            window.speechSynthesis.getVoices();
        };
    }
}

function toggleAutoSpeech() {
    autoSpeakEnabled = !autoSpeakEnabled;
    const btn = document.getElementById("auto-speak-toggle");
    const label = document.getElementById("voice-btn-label");
    
    if (autoSpeakEnabled) {
        btn.classList.add("active");
        label.innerText = "Voice: ON";
    } else {
        btn.classList.remove("active");
        label.innerText = "Voice: OFF";
        if (isSpeaking && window.speechSynthesis) {
            window.speechSynthesis.cancel();
            isSpeaking = false;
        }
    }
}

function toggleTextToSpeech(text, btnElement) {
    if (!('speechSynthesis' in window)) {
        alert("Text-to-speech is not supported in this browser.");
        return;
    }

    if (isSpeaking) {
        window.speechSynthesis.cancel();
        isSpeaking = false;
        if (btnElement) {
            btnElement.innerHTML = "<span>🔊 Listen Aloud</span>";
            btnElement.classList.remove("speaking");
        }
        return;
    }

    const cleanText = text
        .replace(/###.*?\n/g, ". ")
        .replace(/\*\*/g, "")
        .replace(/>/g, "")
        .replace(/\[(.*?)\]\(.*?\)/g, "$1")
        .replace(/[-•]/g, "")
        .replace(/[\u{1F600}-\u{1F64F}|\u{1F300}-\u{1F5FF}|\u{1F680}-\u{1F6FF}|\u{2600}-\u{26FF}|\u{2700}-\u{27BF}]/gu, "");

    currentUtterance = new SpeechSynthesisUtterance(cleanText);
    currentUtterance.rate = 1.0;
    currentUtterance.pitch = 1.0;
    
    const voices = window.speechSynthesis.getVoices();
    const indianVoice = voices.find(v => v.lang.includes("en-IN") || v.name.includes("India"));
    if (indianVoice) currentUtterance.voice = indianVoice;

    currentUtterance.onend = () => {
        isSpeaking = false;
        if (btnElement) {
            btnElement.innerHTML = "<span>🔊 Listen Aloud</span>";
            btnElement.classList.remove("speaking");
        }
    };

    currentUtterance.onerror = () => {
        isSpeaking = false;
        if (btnElement) {
            btnElement.innerHTML = "<span>🔊 Listen Aloud</span>";
            btnElement.classList.remove("speaking");
        }
    };

    window.speechSynthesis.speak(currentUtterance);
    isSpeaking = true;
    if (btnElement) {
        btnElement.innerHTML = "<span>⏹️ Stop Audio</span>";
        btnElement.classList.add("speaking");
    }
}

function handleInputKey(e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        document.getElementById("buddy-form").dispatchEvent(new Event("submit"));
    }
}

function askBuddy(situationText) {
    const input = document.getElementById("buddy-input");
    input.value = situationText;
    input.style.height = "auto";
    input.style.height = (input.scrollHeight) + "px";
    document.getElementById("buddy-form").dispatchEvent(new Event("submit"));
}

function copyToClipboard(text, btnElement) {
    navigator.clipboard.writeText(text).then(() => {
        const originalHtml = btnElement.innerHTML;
        btnElement.innerHTML = "<span>✅ Copied!</span>";
        btnElement.classList.add("btn-copied");
        setTimeout(() => {
            btnElement.innerHTML = originalHtml;
            btnElement.classList.remove("btn-copied");
        }, 2000);
    }).catch(err => {
        console.error("Copy failed", err);
    });
}

function formatLegalBuddyOutput(rawText) {
    let html = rawText;
    const sections = html.split(/(?=###\s+)/g);
    let formattedHtml = "";

    sections.forEach(sec => {
        const trimmed = sec.trim();
        if (!trimmed) return;

        // VERDICT & LEGAL ASSESSMENT
        if (trimmed.startsWith("### 🛑") || trimmed.includes("Legal Assessment")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            const lowerBody = body.toLowerCase();
            
            let verdictType = "permitted";
            let verdictTitle = "✅ LAWFUL / PERMITTED UNDER INDIAN LAW";
            
            if (lowerBody.includes("illegal") || lowerBody.includes("abuse of power") || lowerBody.includes("prohibited")) {
                verdictType = "illegal";
                verdictTitle = "🛑 ILLEGAL / ABUSE OF POWER";
            } else if (lowerBody.includes("scam") || lowerBody.includes("fraud") || lowerBody.includes("criminal offence")) {
                verdictType = "criminal";
                verdictTitle = "🚨 CRIMINAL OFFENCE / SCAM ALERT";
            } else if (lowerBody.includes("violation") || lowerBody.includes("penalty") || lowerBody.includes("offence")) {
                verdictType = "violation";
                verdictTitle = "⚠️ CITIZEN STATUTORY VIOLATION";
            }

            formattedHtml += `
                <div class="verdict-banner ${verdictType}">
                    <div class="verdict-header">${verdictTitle}</div>
                    <div class="verdict-body">${formatInlineMarkdown(body)}</div>
                </div>
            `;
        }
        // GOVERNING LAWS & SECTIONS
        else if (trimmed.startsWith("### 📜") || trimmed.includes("Laws & Sections") || trimmed.includes("Applicable Indian Law")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            const lines = body.split("\n").filter(l => l.trim() && l.trim() !== "*");
            let statutesHtml = lines.map(line => {
                const cleanLine = formatInlineMarkdown(line.replace(/^[\*\-\•]\s*/, ""));
                return `<div class="statute-item-card"><span class="statute-pill">⚖️ Statute</span><div class="statute-desc">${cleanLine}</div></div>`;
            }).join("");

            formattedHtml += `
                <div class="response-section-card">
                    <div class="section-card-title">📜 Governing Indian Laws & Sections</div>
                    <div class="statutes-grid">${statutesHtml}</div>
                </div>
            `;
        }
        // SPOKEN DIALOGUE SCRIPT
        else if (trimmed.startsWith("### 🗣️") || trimmed.includes("Words to Say") || trimmed.includes("Script")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            const cleanScript = body.replace(/^[>"\s]+|[>"\s]+$/g, "");
            formattedHtml += `
                <div class="script-box-container">
                    <div class="script-header">
                        <div class="script-badge">🗣️ Words to Say On the Spot (Dialogue Script)</div>
                        <button type="button" class="btn-copy-script" onclick="copyToClipboard('${escapeQuotes(cleanScript)}', this)">
                            <span>📋 Copy Script</span>
                        </button>
                    </div>
                    <div class="script-quote">"${formatInlineMarkdown(cleanScript)}"</div>
                </div>
            `;
        }
        // STEP BY STEP ACTION PLAN
        else if (trimmed.startsWith("### 🛡️") || trimmed.includes("Step-by-Step Action Plan")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            const steps = body.split(/(?=-\s+\*\*Step\s+\d+)/g).filter(s => s.trim());
            
            let stepsHtml = steps.map((stepText, idx) => {
                const cleanStep = stepText.replace(/^-\s+/, "").trim();
                const titleMatch = cleanStep.match(/\*\*(Step\s+\d+.*?):\*\*(.*)/s);
                if (titleMatch) {
                    return `
                        <div class="step-card">
                            <div class="step-badge">${idx + 1}</div>
                            <div class="step-content">
                                <div class="step-title">${formatInlineMarkdown(titleMatch[1])}</div>
                                <div class="step-desc">${formatInlineMarkdown(titleMatch[2].trim())}</div>
                            </div>
                        </div>
                    `;
                } else {
                    return `
                        <div class="step-card">
                            <div class="step-badge">${idx + 1}</div>
                            <div class="step-content">
                                <div class="step-desc">${formatInlineMarkdown(cleanStep)}</div>
                            </div>
                        </div>
                    `;
                }
            }).join("");

            formattedHtml += `
                <div class="response-section-card">
                    <div class="section-card-title">🛡️ Step-by-Step Action Plan</div>
                    <div class="action-steps-container">${stepsHtml}</div>
                </div>
            `;
        }
        // WHAT NOT TO DO
        else if (trimmed.startsWith("### ⚠️") || trimmed.includes("What NOT to Do")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            formattedHtml += `
                <div class="caution-box">
                    <div class="caution-title">⚠️ What NOT to Do</div>
                    <div class="caution-body">${formatInlineMarkdown(body)}</div>
                </div>
            `;
        }
        // EMERGENCY HELPLINES
        else if (trimmed.startsWith("### 📞") || trimmed.includes("Emergency")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            formattedHtml += `
                <div class="helpline-bar">
                    <div class="helpline-label">🚨 One-Tap Emergency Contacts:</div>
                    <div class="helpline-buttons">
                        <a href="tel:112" class="helpline-btn police">📞 112 (Police)</a>
                        <a href="tel:1930" class="helpline-btn cyber">💻 1930 (Cyber Crime)</a>
                        <a href="tel:1064" class="helpline-btn vigilance">🛡️ 1064 (Anti-Corruption)</a>
                        <a href="tel:1915" class="helpline-btn consumer">🛒 1915 (Consumer)</a>
                    </div>
                </div>
            `;
        }
        // OFFICIAL STATUTE
        else if (trimmed.startsWith("### 🏛️") || trimmed.includes("Official Statutory Source")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            formattedHtml += `
                <div class="source-reference-card">
                    <span>🏛️ Official Statute:</span> ${formatInlineMarkdown(body)}
                </div>
            `;
        }
        // DISCLAIMER
        else if (trimmed.startsWith("### ⚖️") || trimmed.includes("Disclaimer")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            formattedHtml += `
                <div class="disclaimer-card">
                    <strong>⚖️ Legal Notice:</strong> ${formatInlineMarkdown(body)}
                </div>
            `;
        }
        else {
            formattedHtml += `<div class="generic-section">${formatInlineMarkdown(trimmed)}</div>`;
        }
    });

    return formattedHtml;
}

function formatInlineMarkdown(text) {
    if (!text) return "";
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\[(.*?)\]\((.*?)\)/g, '<a href="$2" target="_blank" class="statute-link">$1</a>')
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n/g, '<br>');
}

function escapeQuotes(str) {
    if (!str) return "";
    return str.replace(/'/g, "\\'").replace(/"/g, "&quot;").replace(/\n/g, " ");
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

async function submitBuddyQuery(e) {
    if (e && e.preventDefault) e.preventDefault();
    const input = document.getElementById("buddy-input");
    const query = (input.value || capturedVoiceText || "").trim();
    if (!query) return;

    capturedVoiceText = "";
    const stream = document.getElementById("chat-stream");

    // Render User Message
    const userMsg = document.createElement("div");
    userMsg.className = "chat-bubble user-bubble";
    userMsg.innerHTML = `
        <div class="user-avatar">👤</div>
        <div class="bubble-content">
            <p>${escapeHtml(query)}</p>
        </div>
    `;
    stream.appendChild(userMsg);

    // Reset input
    input.value = "";
    input.style.height = "auto";

    // Render Typing Loader
    const loadingMsg = document.createElement("div");
    loadingMsg.className = "chat-bubble bot-bubble typing-bubble";
    loadingMsg.id = "active-typing-loader";
    loadingMsg.innerHTML = `
        <div class="bot-avatar">⚖️</div>
        <div class="bubble-content">
            <div class="typing-indicator">
                <span class="dot"></span>
                <span class="dot"></span>
                <span class="dot"></span>
            </div>
            <span class="typing-text">Analyzing Indian Law, Supreme Court Guidelines & Defense Procedures...</span>
        </div>
    `;
    stream.appendChild(loadingMsg);
    stream.scrollTop = stream.scrollHeight;

    try {
        const res = await fetch("/api/v1/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query, mode: "hybrid", top_k: 5 })
        });

        const data = await res.json();
        
        const loader = document.getElementById("active-typing-loader");
        if (loader) loader.remove();

        const botMsg = document.createElement("div");
        botMsg.className = "chat-bubble bot-bubble";
        
        const formattedAnswer = formatLegalBuddyOutput(data.answer);
        
        botMsg.innerHTML = `
            <div class="bot-avatar">⚖️</div>
            <div class="bubble-content">
                <div class="bubble-meta">
                    <strong>Indian Citizen Legal Rights Assistant AI</strong>
                    <span class="confidence-pill">Confidence: ${Math.round((data.confidence_score || 0.95) * 100)}%</span>
                </div>
                <div class="legal-answer-payload">
                    ${formattedAnswer}
                </div>
                <div class="response-actions-bar">
                    <button type="button" class="btn-tool" onclick="copyToClipboard('${escapeQuotes(data.answer)}', this)">
                        <span>📋 Copy Full Legal Advice</span>
                    </button>
                    <button type="button" class="btn-tool btn-tts" onclick="toggleTextToSpeech('${escapeQuotes(data.answer)}', this)">
                        <span>🔊 Listen Aloud</span>
                    </button>
                </div>
            </div>
        `;
        stream.appendChild(botMsg);
        stream.scrollTop = stream.scrollHeight;

        // If Auto-Speech is enabled, speak answer automatically
        if (autoSpeakEnabled) {
            toggleTextToSpeech(data.answer, botMsg.querySelector(".btn-tts"));
        }

    } catch (err) {
        const loader = document.getElementById("active-typing-loader");
        if (loader) loader.remove();

        const errorMsg = document.createElement("div");
        errorMsg.className = "chat-bubble bot-bubble";
        errorMsg.innerHTML = `
            <div class="bot-avatar">⚠️</div>
            <div class="bubble-content">
                <p><strong>Connection Error:</strong> Could not reach legal assistant server. Please check your network or refresh.</p>
            </div>
        `;
        stream.appendChild(errorMsg);
        stream.scrollTop = stream.scrollHeight;
    }
}

// Evaluation Tester Function
async function testRetrievalPipeline() {
    const queryInput = document.getElementById("test-query-input");
    const modeSelect = document.getElementById("test-mode-select");
    const container = document.getElementById("test-results-container");

    const query = queryInput.value.trim();
    if (!query) return;

    container.innerHTML = `<div style="color:#64748b;padding:20px;text-align:center;">Running multi-stage retrieval pipeline...</div>`;

    try {
        const res = await fetch("/api/v1/search", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query, mode: modeSelect.value, top_k: 5 })
        });
        const data = await res.json();

        let html = `<div style="margin-bottom:12px;font-size:0.85rem;color:#64748b;">Retrieved <strong>${data.total_results}</strong> candidate sections in <strong>${data.retrieval_latency_ms.toFixed(2)} ms</strong></div>`;
        
        data.results.forEach((r, idx) => {
            const doc = r.document;
            const score = r.final_evidence_score || r.hybrid_score || r.dense_score || r.bm25_score || 0;
            html += `
                <div class="candidate-card">
                    <div class="candidate-header">
                        <span>#${idx + 1} Section ${doc.section_number}: ${escapeHtml(doc.section_title)}</span>
                        <span class="candidate-score">Score: ${score.toFixed(4)}</span>
                    </div>
                    <div class="candidate-act">${escapeHtml(doc.act_title)} (${doc.ministry})</div>
                    <div class="candidate-text">${escapeHtml(doc.section_text.substring(0, 320))}...</div>
                </div>
            `;
        });
        container.innerHTML = html;
    } catch (e) {
        container.innerHTML = `<div style="color:#ef4444;padding:20px;">Search test failed: ${e.message}</div>`;
    }
}
