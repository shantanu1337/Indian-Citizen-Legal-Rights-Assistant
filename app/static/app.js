// Indian Citizen Legal Rights Assistant — Client Engine with Robust Voice-to-Speech (STT) & TTS

document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initComposerAutoExpand();
    initSpeechSynthesis();
});

let isSpeaking = false;
let currentUtterance = null;
let isRecording = false;
let recognition = null;
let silenceTimer = null;
let finalTranscribedQuery = "";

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
        this.style.height = Math.min(120, this.scrollHeight) + "px";
    });
}

/* ===================================================
   ROBUST VOICE-TO-TEXT SPEECH RECOGNITION & AUTO-ENTER
   =================================================== */
async function toggleVoiceInput(event) {
    if (event) {
        event.preventDefault();
        event.stopPropagation();
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        alert("Speech-to-text recognition requires Google Chrome, Microsoft Edge, Brave, or Chrome on Android. Please use a supported browser.");
        return;
    }

    if (isRecording) {
        // If already recording, stop and auto-submit
        stopRecordingState();
        if (finalTranscribedQuery.trim().length > 0) {
            autoSubmitQuery(finalTranscribedQuery);
        }
        return;
    }

    // Cancel any active bot speaking before recording user
    if (isSpeaking && window.speechSynthesis) {
        window.speechSynthesis.cancel();
        isSpeaking = false;
    }

    // Request Mic permission explicitly if mediaDevices is available
    try {
        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            // Release track immediately after permission check
            stream.getTracks().forEach(track => track.stop());
        }
    } catch (err) {
        console.warn("Microphone permission prompt warning:", err);
        const statusText = document.getElementById("composer-status-text");
        if (statusText && (err.name === "NotAllowedError" || err.name === "PermissionDeniedError")) {
            statusText.innerHTML = "⚠️ <strong style='color:#ef4444;'>Microphone permission denied.</strong> Please click the camera/mic icon in your address bar to allow access.";
            return;
        }
    }

    startRecognitionSession(SpeechRecognition);
}

function startRecognitionSession(SpeechRecognitionClass) {
    try {
        if (recognition) {
            try { recognition.abort(); } catch (e) {}
        }

        recognition = new SpeechRecognitionClass();
        recognition.continuous = false; // Capture continuous utterance and trigger auto-enter on pause
        recognition.interimResults = true;
        recognition.maxAlternatives = 1;
        recognition.lang = "en-IN"; // Prefer Indian English

        finalTranscribedQuery = "";

        recognition.onstart = () => {
            isRecording = true;
            const micBtn = document.getElementById("mic-button");
            const statusText = document.getElementById("composer-status-text");
            const input = document.getElementById("buddy-input");

            if (micBtn) {
                micBtn.classList.add("recording");
                micBtn.innerHTML = '<span class="mic-icon">🔴</span>';
                micBtn.title = "Recording... Tap to stop & auto-send";
            }
            if (statusText) {
                statusText.innerHTML = "🎙️ <strong style='color:#ef4444;'>LISTENING...</strong> Speak your legal query clearly (auto-sends when done)";
            }
            if (input) {
                input.placeholder = "🎙️ Listening... Speak now (will auto-enter when you finish)";
            }
        };

        recognition.onresult = (event) => {
            let interimTranscript = "";
            let finalPart = "";

            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalPart += event.results[i][0].transcript;
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }

            const currentSpokenText = (finalPart || interimTranscript).trim();
            if (currentSpokenText) {
                finalTranscribedQuery = currentSpokenText;
                const input = document.getElementById("buddy-input");
                if (input) {
                    input.value = currentSpokenText;
                    input.style.height = "auto";
                    input.style.height = Math.min(120, input.scrollHeight) + "px";
                }

                // Reset silence timer on every spoken syllable
                clearTimeout(silenceTimer);
                silenceTimer = setTimeout(() => {
                    if (isRecording && finalTranscribedQuery.trim().length > 0) {
                        try { recognition.stop(); } catch (e) {}
                    }
                }, 1200);
            }
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error:", event.error);
            clearTimeout(silenceTimer);
            const statusText = document.getElementById("composer-status-text");
            
            if (event.error === "not-allowed" || event.error === "service-not-allowed") {
                if (statusText) {
                    statusText.innerHTML = "⚠️ <strong style='color:#ef4444;'>Microphone blocked.</strong> Click the lock/settings icon in the URL bar to allow microphone access.";
                }
            } else if (event.error !== "no-speech") {
                if (statusText) {
                    statusText.innerHTML = `⚠️ Voice capture error (${event.error}). Please type your query or try again.`;
                }
            }
            stopRecordingState();
        };

        recognition.onend = () => {
            clearTimeout(silenceTimer);
            const captured = finalTranscribedQuery.trim();
            stopRecordingState();

            // Automatic Enter / Auto-Submit if we have text
            if (captured.length > 0) {
                autoSubmitQuery(captured);
            }
        };

        recognition.start();

    } catch (e) {
        console.error("Failed to start SpeechRecognition:", e);
        stopRecordingState();
    }
}

function stopRecordingState() {
    isRecording = false;
    clearTimeout(silenceTimer);
    if (recognition) {
        try { recognition.stop(); } catch (e) {}
    }

    const micBtn = document.getElementById("mic-button");
    const statusText = document.getElementById("composer-status-text");
    const input = document.getElementById("buddy-input");

    if (micBtn) {
        micBtn.classList.remove("recording");
        micBtn.innerHTML = '<span class="mic-icon">🎙️</span>';
        micBtn.title = "Click to speak & auto-send";
    }
    if (statusText && !statusText.innerHTML.includes("Microphone blocked")) {
        statusText.innerHTML = "🛡️ Privacy Guard: Automatically protects your Aadhaar, PAN, phone & vehicle numbers.";
    }
    if (input) {
        input.placeholder = "Type your legal question or tap mic to speak...";
    }
}

function autoSubmitQuery(textToSend) {
    const input = document.getElementById("buddy-input");
    if (input) {
        input.value = textToSend;
        input.style.height = "auto";
    }
    finalTranscribedQuery = "";
    const form = document.getElementById("buddy-form");
    if (form) {
        form.dispatchEvent(new Event("submit"));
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
    const query = (input.value || finalTranscribedQuery || "").trim();
    if (!query) return;

    finalTranscribedQuery = "";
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
