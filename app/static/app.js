// Indian Citizen Legal Rights Assistant — Client Logic with Full PWA Install Support

document.addEventListener("DOMContentLoaded", () => {
    initNavigation();
    initComposerAutoExpand();
    initSpeechRecognition();
    initSpeechSynthesis();
    initPwaInstall();
    initLanguageSelector();
});

let isSpeaking = false;
let currentUtterance = null;
let deferredInstallPrompt = null;
let speechRecognition = null;
let isListening = false;
let speechBaseText = "";
let speechLanguageFallbackTried = false;
let selectedLanguage = "en";

/* ===================================================
   LANGUAGE SELECTOR (MULTILINGUAL SUPPORT)
   =================================================== */
function initLanguageSelector() {
    const langSelect = document.getElementById("lang-select");
    if (!langSelect) return;

    // Restore saved language preference
    const savedLang = localStorage.getItem("iclr-lang");
    if (savedLang) {
        selectedLanguage = savedLang;
        langSelect.value = savedLang;
    }

    langSelect.addEventListener("change", function() {
        selectedLanguage = this.value;
        localStorage.setItem("iclr-lang", selectedLanguage);
        const langName = this.options[this.selectedIndex].text;
        updateComposerStatus(`🌐 Language set to: ${langName}`);
        setTimeout(() => updateComposerStatus("🛡️ Privacy Guard: Automatically protects your Aadhaar, PAN, phone & vehicle numbers."), 3000);
    });
}

function getSelectedLanguage() {
    const langSelect = document.getElementById("lang-select");
    if (langSelect && langSelect.value) {
        selectedLanguage = langSelect.value;
        return langSelect.value;
    }
    return selectedLanguage || localStorage.getItem("iclr-lang") || "en";
}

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
   SPEECH-TO-TEXT (CITIZEN QUESTION INPUT)
   =================================================== */
function initSpeechRecognition() {
    const micButton = document.getElementById("mic-button");
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!micButton) return;

    if (!SpeechRecognition) {
        micButton.disabled = true;
        micButton.title = "Speech recognition is not supported in this browser";
        micButton.setAttribute("aria-label", "Speech recognition is not supported in this browser");
        return;
    }

    speechRecognition = new SpeechRecognition();
    speechRecognition.lang = "en-IN";
    speechRecognition.continuous = false;
    speechRecognition.interimResults = true;
    speechRecognition.maxAlternatives = 1;

    speechRecognition.onstart = () => {
        isListening = true;
        micButton.classList.add("listening");
        micButton.setAttribute("aria-pressed", "true");
        micButton.title = "Stop listening";
        micButton.setAttribute("aria-label", "Stop listening");
        updateComposerStatus("Listening... speak your legal question");
    };

    speechRecognition.onresult = (event) => {
        const transcript = Array.from(event.results)
            .map(result => result[0].transcript)
            .join("")
            .trim();
        const separator = speechBaseText && transcript ? " " : "";
        const input = document.getElementById("buddy-input");
        if (input) {
            input.value = speechBaseText + separator + transcript;
            input.dispatchEvent(new Event("input"));
        }
    };

    speechRecognition.onerror = (event) => {
        if (event.error === "network" && speechRecognition.lang === "en-IN" && !speechLanguageFallbackTried) {
            speechLanguageFallbackTried = true;
            isListening = false;
            speechRecognition.lang = "en-US";
            updateComposerStatus("Retrying speech recognition...");
            return;
        }

        const messages = {
            "not-allowed": "Microphone permission was denied",
            "audio-capture": "No microphone was found",
            "network": "Browser speech service unavailable. Try Chrome or Edge with microphone access enabled."
        };
        updateComposerStatus(messages[event.error] || "Could not hear that. Please try again.");
    };

    speechRecognition.onend = () => {
        if (speechLanguageFallbackTried && speechRecognition.lang === "en-US" && !isListening) {
            speechLanguageFallbackTried = false;
            updateComposerStatus("Retrying speech recognition...");
            setTimeout(() => {
                try {
                    speechRecognition.start();
                } catch (error) {
                    updateComposerStatus("Could not restart speech recognition. Please try again.");
                }
            }, 150);
            return;
        }

        isListening = false;
        micButton.classList.remove("listening");
        micButton.setAttribute("aria-pressed", "false");
        micButton.title = "Speak your legal question";
        micButton.setAttribute("aria-label", "Speak your legal question");
        setTimeout(() => updateComposerStatus("🛡️ Privacy Guard: Automatically protects your Aadhaar, PAN, phone & vehicle numbers."), 2500);
    };
}

function updateComposerStatus(message) {
    const status = document.getElementById("composer-status-text");
    if (status) status.textContent = message;
}

function toggleSpeechRecognition() {
    if (!speechRecognition) {
        updateComposerStatus("Speech recognition is not supported in this browser.");
        return;
    }

    if (isListening) {
        speechRecognition.stop();
        return;
    }

    const input = document.getElementById("buddy-input");
    speechBaseText = (input && input.value ? input.value : "").trim();
    speechRecognition.lang = "en-IN";
    speechLanguageFallbackTried = false;
    try {
        speechRecognition.start();
    } catch (error) {
        updateComposerStatus("Microphone is already starting. Please try again.");
    }
}

/* ===================================================
   PROGRESSIVE WEB APP (PWA) INSTALL LOGIC
   =================================================== */
function initPwaInstall() {
    // 1. Register Service Worker
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
            navigator.serviceWorker.register('/sw.js')
                .then((reg) => console.log('[PWA] Service Worker registered successfully:', reg.scope))
                .catch((err) => console.warn('[PWA] Service Worker registration failed:', err));
        });
    }

    // 2. Listen for BeforeInstallPrompt Event (Android, Chrome, Edge, Desktop)
    window.addEventListener('beforeinstallprompt', (e) => {
        e.preventDefault();
        deferredInstallPrompt = e;
        const installBtn = document.getElementById('pwa-install-btn');
        if (installBtn) {
            installBtn.style.display = 'inline-flex';
            installBtn.classList.add('pulse-install');
        }
    });

    // 3. Listen for successful App Installation
    window.addEventListener('appinstalled', () => {
        deferredInstallPrompt = null;
        const installBtn = document.getElementById('pwa-install-btn');
        if (installBtn) {
            installBtn.innerHTML = '<span>✅ App Installed</span>';
            setTimeout(() => { installBtn.style.display = 'none'; }, 4000);
        }
    });
}

function triggerPwaInstall() {
    // Check if on iOS Safari
    const isIos = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
    const isStandalone = window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone;

    if (isStandalone) {
        alert("ICLR Lawyer is already installed on your device!");
        return;
    }

    if (deferredInstallPrompt) {
        // Native Android / Desktop Chrome prompt
        deferredInstallPrompt.prompt();
        deferredInstallPrompt.userChoice.then((choiceResult) => {
            if (choiceResult.outcome === 'accepted') {
                console.log('[PWA] User accepted the install prompt');
            } else {
                console.log('[PWA] User dismissed the install prompt');
            }
            deferredInstallPrompt = null;
        });
    } else if (isIos) {
        // Show iOS instructions modal
        const modal = document.getElementById('ios-install-modal');
        if (modal) modal.classList.add('active');
    } else {
        // Fallback for browsers that don't emit beforeinstallprompt immediately
        alert("To install as an app:\n\n• On Android/Chrome: Tap Chrome menu (⋮) -> 'Install App' or 'Add to Home screen'\n• On iPhone/Safari: Tap Share button (⎋) -> 'Add to Home Screen'\n• On PC/Mac: Click the install icon (⊕) in the browser address bar");
    }
}

function closeIosInstallModal(event) {
    if (event) event.stopPropagation();
    const modal = document.getElementById('ios-install-modal');
    if (modal) modal.classList.remove('active');
}

/* ===================================================
   TEXT-TO-SPEECH (BOT VOICE SYNTHESIS FOR LISTEN ALOUD)
   =================================================== */
function initSpeechSynthesis() {
    if ('speechSynthesis' in window) {
        window.speechSynthesis.getVoices();
        window.speechSynthesis.onvoiceschanged = () => {
            window.speechSynthesis.getVoices();
        };
    }
}

const LANG_TO_BCP47 = {
    en: "en-IN",
    hinglish: "en-IN",
    hi: "hi-IN",
    mr: "mr-IN",
    bn: "bn-IN",
    ta: "ta-IN",
    te: "te-IN",
    kn: "kn-IN",
    ml: "ml-IN",
    gu: "gu-IN",
    pa: "pa-IN",
    or: "or-IN",
    as: "as-IN",
    ur: "ur-IN",
    ne: "ne-NP",
    sa: "hi-IN",
    kok: "hi-IN",
    mai: "hi-IN",
    doi: "hi-IN",
    brx: "hi-IN",
    ks: "ur-IN",
    sd: "ur-IN",
    mni: "bn-IN",
    sat: "hi-IN"
};

function detectSpeechLang(text) {
    // Detect actual script in text so even auto-detected responses use the right voice
    if (/[\u0900-\u097F]/.test(text)) return "hi-IN"; // Devanagari (Hindi/Marathi/Sanskrit/etc.)
    if (/[\u0980-\u09FF]/.test(text)) return "bn-IN"; // Bengali/Assamese
    if (/[\u0A00-\u0A7F]/.test(text)) return "pa-IN"; // Gurmukhi (Punjabi)
    if (/[\u0A80-\u0AFF]/.test(text)) return "gu-IN"; // Gujarati
    if (/[\u0B00-\u0B7F]/.test(text)) return "or-IN"; // Odia
    if (/[\u0B80-\u0BFF]/.test(text)) return "ta-IN"; // Tamil
    if (/[\u0C00-\u0C7F]/.test(text)) return "te-IN"; // Telugu
    if (/[\u0C80-\u0CFF]/.test(text)) return "kn-IN"; // Kannada
    if (/[\u0D00-\u0D7F]/.test(text)) return "ml-IN"; // Malayalam
    if (/[\u0600-\u06FF]/.test(text)) return "ur-IN"; // Urdu/Kashmiri/Sindhi

    const selected = getSelectedLanguage();
    return LANG_TO_BCP47[selected] || "en-IN";
}

function cleanTextForSpeech(rawText) {
    return rawText
        // Remove markdown links [text](url) -> text
        .replace(/\[([^\]]+)\]\([^)]+\)/g, "$1")
        // Remove bare URLs so TTS doesn't read https://...
        .replace(/https?:\/\/\S+/gi, "")
        // Turn markdown headings (### Title) into natural pauses
        .replace(/^#{1,6}\s*/gm, "")
        // Remove markdown bold/italic/code/blockquote/list symbols
        .replace(/[*_`~>|]/g, "")
        .replace(/^\s*[-•]\s+/gm, "")
        // Replace slashes (e.g., "LAWFUL / PERMITTED") with a natural pause
        .replace(/\s*\/\s*/g, ", ")
        // Remove emojis, pictographs, variation selectors, and dingbats
        .replace(/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}\u{FE00}-\u{FE0F}\u{200D}]/gu, "")
        // Collapse repeated punctuation and whitespace
        .replace(/["""]/g, "")
        .replace(/\n{2,}/g, ". ")
        .replace(/\n/g, ". ")
        .replace(/\s{2,}/g, " ")
        .replace(/([.?!।])\s*[.?!।]+/g, "$1 ")
        .trim();
}

function splitSpeechChunks(text, maxLen = 200) {
    const sentences = text.split(/(?<=[.?!।])\s+/);
    const chunks = [];
    let current = "";
    for (const s of sentences) {
        if (!s.trim()) continue;
        if ((current + " " + s).trim().length <= maxLen) {
            current = (current ? current + " " : "") + s.trim();
        } else {
            if (current) chunks.push(current);
            current = s.trim();
        }
    }
    if (current) chunks.push(current);
    return chunks.length ? chunks : [text];
}

let activeTtsBtn = null;
let activeTtsDefaultHtml = "<span>🔊 Listen Aloud</span>";
let activeAudio = null;
let activeAudioUrl = null;

function resetTtsButton(btn, defaultHtml) {
    if (btn) {
        btn.innerHTML = defaultHtml || "<span>🔊 Listen Aloud</span>";
        btn.classList.remove("speaking");
    }
}

function stopActiveTts() {
    if (activeAudio) {
        activeAudio.pause();
        activeAudio.currentTime = 0;
        activeAudio = null;
    }
    if (activeAudioUrl) {
        URL.revokeObjectURL(activeAudioUrl);
        activeAudioUrl = null;
    }
    if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
    }
    isSpeaking = false;
    resetTtsButton(activeTtsBtn, activeTtsDefaultHtml);
    activeTtsBtn = null;
}

async function playSpeechText(sourceText, btnElement, defaultHtml, loadingHtml, playingHtml) {
    const wasSameBtn = activeTtsBtn === btnElement;
    if (isSpeaking) {
        stopActiveTts();
        if (wasSameBtn) return;
    }

    const cleanText = cleanTextForSpeech(sourceText);
    if (!cleanText) return;

    isSpeaking = true;
    activeTtsBtn = btnElement;
    activeTtsDefaultHtml = defaultHtml;
    if (btnElement) {
        btnElement.innerHTML = loadingHtml;
        btnElement.classList.add("speaking");
    }

    try {
        const res = await fetch("/api/v1/tts", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: cleanText, language: getSelectedLanguage() })
        });
        if (!res.ok) throw new Error(`TTS HTTP ${res.status}`);

        const blob = await res.blob();
        if (!isSpeaking) return;

        activeAudioUrl = URL.createObjectURL(blob);
        activeAudio = new Audio(activeAudioUrl);
        if (btnElement) btnElement.innerHTML = playingHtml;

        activeAudio.onended = () => stopActiveTts();
        activeAudio.onerror = () => stopActiveTts();
        await activeAudio.play();
    } catch (err) {
        console.warn("[TTS] Neural TTS failed, falling back to browser speech:", err);
        if (!('speechSynthesis' in window) || !isSpeaking) {
            stopActiveTts();
            return;
        }
        const targetBcp47 = detectSpeechLang(cleanText);
        const langPrefix = targetBcp47.split("-")[0];
        const voices = window.speechSynthesis.getVoices();
        let chosenVoice =
            voices.find(v => v.lang.toLowerCase() === targetBcp47.toLowerCase()) ||
            voices.find(v => v.lang.toLowerCase().startsWith(langPrefix + "-"));

        const chunks = splitSpeechChunks(cleanText);
        let idx = 0;
        if (btnElement) btnElement.innerHTML = playingHtml;

        function speakNext() {
            if (!isSpeaking || idx >= chunks.length) {
                stopActiveTts();
                return;
            }
            const utter = new SpeechSynthesisUtterance(chunks[idx++]);
            utter.lang = targetBcp47;
            if (chosenVoice) utter.voice = chosenVoice;
            utter.onend = () => { if (isSpeaking) speakNext(); };
            utter.onerror = () => stopActiveTts();
            currentUtterance = utter;
            window.speechSynthesis.speak(utter);
        }
        speakNext();
    }
}

function toggleTextToSpeech(text, btnElement) {
    const bubbleContent = btnElement ? btnElement.closest(".bubble-content") : null;
    const payloadEl = bubbleContent ? bubbleContent.querySelector(".legal-answer-payload") : null;
    let sourceText = text;
    if (payloadEl) {
        const clone = payloadEl.cloneNode(true);
        clone.querySelectorAll("button, .btn-copy-script, .btn-section-play").forEach(el => el.remove());
        sourceText = clone.innerText;
    }
    playSpeechText(
        sourceText,
        btnElement,
        "<span>🔊 Listen Aloud</span>",
        "<span>⏳ Loading Audio...</span>",
        "<span>⏹️ Stop Audio</span>"
    );
}

function playSectionAudio(btnElement) {
    const section = btnElement.closest(".verdict-banner, .response-section-card, .script-box-container, .caution-box");
    if (!section) return;

    let sourceText = "";
    if (section.classList.contains("script-box-container")) {
        const quote = section.querySelector(".script-quote");
        sourceText = quote ? quote.innerText : section.innerText;
    } else {
        const clone = section.cloneNode(true);
        clone.querySelectorAll("button, .btn-copy-script, .btn-section-play").forEach(el => el.remove());
        sourceText = clone.innerText;
    }

    playSpeechText(sourceText, btnElement, "▶", "⏳", "⏹");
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
            const primaryVerdict = lowerBody.split(/\bhowever\b|\bbut\b|\balthough\b/)[0];
            
            let verdictType = "permitted";
            let verdictTitle = "✅ LAWFUL / PERMITTED UNDER INDIAN LAW";
            
            if (primaryVerdict.includes("illegal") || primaryVerdict.includes("abuse of power") || primaryVerdict.includes("prohibited") || body.startsWith("🛑")) {
                verdictType = "illegal";
                verdictTitle = "🛑 ILLEGAL / ABUSE OF POWER";
            } else if (primaryVerdict.includes("scam") || primaryVerdict.includes("fraud") || primaryVerdict.includes("criminal offence") || body.startsWith("🚨")) {
                verdictType = "criminal";
                verdictTitle = "🚨 CRIMINAL OFFENCE / SCAM ALERT";
            } else if (primaryVerdict.includes("violation") || primaryVerdict.includes("penalty") || primaryVerdict.includes("offence") || body.startsWith("⚠️")) {
                verdictType = "violation";
                verdictTitle = "⚠️ CITIZEN STATUTORY VIOLATION";
            }

            formattedHtml += `
                <div class="verdict-banner ${verdictType}">
                    <div class="verdict-header">
                        <span>${verdictTitle}</span>
                        <button type="button" class="btn-section-play" onclick="playSectionAudio(this)" title="Listen to this section" aria-label="Listen to this section">▶</button>
                    </div>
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
                    <div class="section-card-title">
                        <span>📜 Governing Indian Laws & Sections</span>
                        <button type="button" class="btn-section-play" onclick="playSectionAudio(this)" title="Listen to Governing Laws" aria-label="Listen to Governing Laws">▶</button>
                    </div>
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
                        <div class="script-actions">
                            <button type="button" class="btn-section-play" onclick="playSectionAudio(this)" title="Listen to Dialogue Script" aria-label="Listen to Dialogue Script">▶</button>
                            <button type="button" class="btn-copy-script" onclick="copyToClipboard('${escapeQuotes(cleanScript)}', this)">
                                <span>📋 Copy Script</span>
                            </button>
                        </div>
                    </div>
                    <div class="script-quote">"${formatInlineMarkdown(cleanScript)}"</div>
                </div>
            `;
        }
        // STEP BY STEP ACTION PLAN
        else if (trimmed.startsWith("### 🛡️") || trimmed.includes("Step-by-Step Action Plan")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            const steps = body.split(/(?=-\s+\*\*)/g).filter(s => s.trim());
            
            let stepsHtml = steps.map((stepText, idx) => {
                const cleanStep = stepText.replace(/^-\s+/, "").trim();
                const titleMatch = cleanStep.match(/\*\*(.*?):\*\*(.*)/s);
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
                    <div class="section-card-title">
                        <span>🛡️ Step-by-Step Action Plan</span>
                        <button type="button" class="btn-section-play" onclick="playSectionAudio(this)" title="Listen to Action Plan" aria-label="Listen to Action Plan">▶</button>
                    </div>
                    <div class="action-steps-container">${stepsHtml}</div>
                </div>
            `;
        }
        // WHAT NOT TO DO
        else if (trimmed.startsWith("### ⚠️") || trimmed.includes("What NOT to Do")) {
            const body = trimmed.replace(/###.*?\n/, "").trim();
            formattedHtml += `
                <div class="caution-box">
                    <div class="caution-title">
                        <span>⚠️ What NOT to Do</span>
                        <button type="button" class="btn-section-play" onclick="playSectionAudio(this)" title="Listen to What NOT to Do" aria-label="Listen to What NOT to Do">▶</button>
                    </div>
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

async function readApiResponse(response) {
    const responseText = await response.text();
    let data = null;

    try {
        data = responseText ? JSON.parse(responseText) : {};
    } catch (error) {
        if (!response.ok) {
            throw new Error(`Server error (${response.status}): ${responseText.replace(/<[^>]*>/g, "").trim() || "The server returned an unreadable response."}`);
        }
        throw new Error("The server returned an invalid response. Please restart the application and try again.");
    }

    if (!response.ok) {
        throw new Error(data.detail || data.message || `Server error (${response.status})`);
    }

    return data;
}

function renderVerificationSources(citations) {
    if (!Array.isArray(citations) || citations.length === 0) return "";

    // Deduplicate by act + section and show top 3 authoritative sources
    const seen = new Set();
    const unique = [];
    for (const c of citations) {
        const key = `${c.act || ""}|${c.section || ""}`;
        if (seen.has(key)) continue;
        seen.add(key);
        unique.push(c);
        if (unique.length >= 3) break;
    }

    const itemsHtml = unique.map(c => {
        const act = escapeHtml(c.act || "Indian Statute");
        const sec = escapeHtml(c.section ? `Section ${c.section}` : "");
        const chapter = c.chapter ? ` (${escapeHtml(c.chapter)})` : "";
        const title = escapeHtml(c.title || "");
        const url = escapeHtml(c.source_url || "https://www.indiacode.nic.in");
        let hostLabel = "indiacode.nic.in";
        try {
            hostLabel = new URL(c.source_url || "https://www.indiacode.nic.in").hostname.replace(/^www\./, "");
        } catch (e) {}

        return `
            <div class="verify-source-item">
                <div class="verify-source-meta">
                    <div class="verify-source-statute">📜 <strong>${act}</strong>${sec ? ` — ${sec}` : ""}${chapter}</div>
                    ${title ? `<div class="verify-source-title">${title}</div>` : ""}
                </div>
                <a href="${url}" target="_blank" rel="noopener noreferrer" class="verify-source-link">
                    <span>🔗 Verify on ${escapeHtml(hostLabel)} ↗</span>
                </a>
            </div>
        `;
    }).join("");

    return `
        <div class="verify-sources-card">
            <div class="verify-sources-header">
                <span>🏛️ Official Law Verification (Basis of This Answer)</span>
            </div>
            <p class="verify-sources-sub">Tap any official Government of India statute link below so you or a police officer can verify the exact law directly:</p>
            <div class="verify-sources-list">
                ${itemsHtml}
            </div>
        </div>
    `;
}

async function submitBuddyQuery(e) {
    if (e && e.preventDefault) e.preventDefault();
    const input = document.getElementById("buddy-input");
    const query = (input.value || "").trim();
    if (!query) return;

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
            <div class="bot-avatar">🛂</div>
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
            body: JSON.stringify({ question: query, query: query, mode: "hybrid", top_k: 5, language: getSelectedLanguage() })
        });

        const data = await readApiResponse(res);
        
        const loader = document.getElementById("active-typing-loader");
        if (loader) loader.remove();

        const botMsg = document.createElement("div");
        botMsg.className = "chat-bubble bot-bubble";
        
        const formattedAnswer = formatLegalBuddyOutput(data.answer);
        const verificationHtml = renderVerificationSources(data.citations);
        
        botMsg.innerHTML = `
            <div class="bot-avatar">🛂</div>
            <div class="bubble-content">
                <div class="bubble-meta">
                    <strong>Indian Citizen Legal Rights Assistant AI</strong>
                </div>
                <div class="legal-answer-payload">
                    ${formattedAnswer}
                </div>
                ${verificationHtml}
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
                <p><strong>Connection Error:</strong> ${escapeHtml(err.message || "Could not reach legal assistant server. Please check your network or refresh.")}</p>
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
        const data = await readApiResponse(res);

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
