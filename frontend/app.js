let API_URL = 'http://localhost:8000';

// Global State
let token = localStorage.getItem('token') || null;
let sessionId = null;
let questions = [];
let currentQuestionIndex = 0;
let isRecording = false;
let recognition = null;
let currentTranscript = "";

// Auth DOM Elements
const authView = document.getElementById('auth-view');
const appDashboard = document.getElementById('app-dashboard');
const authTitle = document.getElementById('auth-title');
const authForm = document.getElementById('auth-form');
const usernameInput = document.getElementById('username-input');
const emailInput = document.getElementById('email-input');
const passwordInput = document.getElementById('password-input');
const authSubmitBtn = document.getElementById('auth-submit-btn');
const authSwitchText = document.getElementById('auth-switch-text');
const authSwitchLink = document.getElementById('auth-switch-link');
const authError = document.getElementById('auth-error');
const verifyOverlay = document.getElementById('verification-overlay');
const verifyTokenInput = document.getElementById('verify-token-input');
const verifySubmitBtn = document.getElementById('verify-submit-btn');
const verifyCloseBtn = document.getElementById('verify-close-btn');
const logoutBtn = document.getElementById('logout-btn');

// App DOM Elements
const connStatusDot = document.getElementById('connection-status');
const connStatusText = document.getElementById('connection-text');
const dashboardView = document.getElementById('dashboard-view');
const mockView = document.getElementById('mock-view');
const resumeView = document.getElementById('resume-view');
const aptitudeView = document.getElementById('aptitude-view');
const startBtn = document.getElementById('start-session-btn');
const interviewView = document.getElementById('interview-view');
const questionText = document.getElementById('question-text');
const questionNumber = document.getElementById('question-number');
const recordBtn = document.getElementById('record-btn');
const recordingStatus = document.getElementById('recording-status');
const transcriptBox = document.getElementById('transcript-text');
const submitBtn = document.getElementById('submit-answer-btn');
const nextBtn = document.getElementById('next-question-btn');
const finishBtn = document.getElementById('finish-btn');
const feedbackPanel = document.getElementById('feedback-panel');
const scoreCircle = document.getElementById('score-circle');
const scoreText = document.getElementById('score-text');
const feedbackText = document.getElementById('feedback-text');
const sentimentBadge = document.getElementById('sentiment-badge');

let authMode = 'login'; // 'login' or 'signup'

// Initialize
async function init() {
    // 1. Mandatory Protocol Check
    if (window.location.protocol === 'file:') {
        const warning = document.getElementById('protocol-warning');
        if (warning) warning.classList.remove('hidden');
        console.error("Backend communication will be blocked on file:// protocol");
    }

    // 2. Dynamic API Discovery
    const endpoints = ['http://localhost:8000', 'http://127.0.0.1:8000'];
    let connected = false;

    for (const url of endpoints) {
        try {
            console.log(`Checking backend at: ${url}`);
            const res = await fetch(`${url}/`, {
                mode: 'cors',
                credentials: 'omit'
            });
            if (res.ok) {
                API_URL = url;
                connected = true;
                console.log(`Successfully connected to backend at ${url}`);
                break;
            }
        } catch (e) {
            console.warn(`Backend at ${url} not reachable.`);
        }
    }

    if (connected) {
        connStatusDot.className = "dot connected";
        connStatusText.innerText = "Backend Connected";
    } else {
        connStatusDot.className = "dot disconnected";
        connStatusText.innerText = "Backend Disconnected";
    }

    if (token) {
        showApp();
    } else {
        showAuth();
    }
    setupSpeechRecognition();
}

function showAuth() {
    authView.classList.remove('hidden');
    appDashboard.classList.add('hidden');
    interviewView.classList.add('hidden');
}

function showApp() {
    authView.classList.add('hidden');
    appDashboard.classList.remove('hidden');
    loadQuestions();
}

// Navigation Logic
document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');

        ['dashboard-view', 'resume-view', 'mock-view', 'aptitude-view'].forEach(id => {
            document.getElementById(id).classList.add('hidden');
        });
        document.getElementById(e.target.dataset.target).classList.remove('hidden');
        interviewView.classList.add('hidden');
    });
});

// Auth Switch Logic
authSwitchLink.addEventListener('click', (e) => {
    e.preventDefault();
    authError.classList.add('hidden');
    if (authMode === 'login') {
        authMode = 'signup';
        authTitle.innerText = 'Sign Up';
        emailInput.style.display = 'block';
        emailInput.required = true;
        authSubmitBtn.innerText = 'Create Account';
        authSwitchText.innerText = 'Already have an account?';
        authSwitchLink.innerText = 'Log In';
    } else {
        authMode = 'login';
        authTitle.innerText = 'Log In';
        emailInput.style.display = 'none';
        emailInput.required = false;
        authSubmitBtn.innerText = 'Sign In';
        authSwitchText.innerText = "Don't have an account?";
        authSwitchLink.innerText = 'Sign Up';
    }
});

// Auth Form Submission
authForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    authError.classList.add('hidden');
    const username = usernameInput.value;
    const password = passwordInput.value;

    try {
        if (authMode === 'signup') {
            const email = emailInput.value;
            authSubmitBtn.disabled = true;
            authSubmitBtn.innerText = 'Creating Account...';

            const res = await fetch(`${API_URL}/signup`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ username, email, password })
            });
            const data = await res.json();

            authSubmitBtn.disabled = false;
            authSubmitBtn.innerText = 'Create Account';

            if (!res.ok) throw new Error(data.detail || 'Signup failed');

            // Show verification overlay
            verifyOverlay.classList.remove('hidden');
            verifyTokenInput.value = ''; // Clear previous
            verifyTokenInput.focus();
        } else {
            // Login uses form data
            const formData = new URLSearchParams();
            formData.append('username', username);
            formData.append('password', password);

            const res = await fetch(`${API_URL}/login`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
                body: formData
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Login failed');

            token = data.access_token;
            localStorage.setItem('token', token);
            showApp();

            // Auto switch to dashboard view
            document.querySelector('[data-target="dashboard-view"]').click();
        }
    } catch (e) {
        authError.innerText = e.message;
        authError.classList.remove('hidden');
    }
});

// Verification Logic
verifySubmitBtn.addEventListener('click', async () => {
    const vToken = verifyTokenInput.value.trim();
    if (!vToken) return;
    try {
        verifySubmitBtn.disabled = true;
        verifySubmitBtn.innerText = 'Verifying...';

        const res = await fetch(`${API_URL}/verify-email?token=${vToken}`);
        const data = await res.json();

        verifySubmitBtn.disabled = false;
        verifySubmitBtn.innerText = 'Verify Account';

        if (!res.ok) throw new Error(data.detail);

        alert("Email verified! You can now log in.");
        verifyOverlay.classList.add('hidden');
        authSwitchLink.click(); // Switch to login view
    } catch (e) {
        alert(e.message);
    }
});

verifyCloseBtn.addEventListener('click', () => {
    verifyOverlay.classList.add('hidden');
});

logoutBtn.addEventListener('click', () => {
    token = null;
    localStorage.removeItem('token');
    showAuth();
});

// Resume Upload Logic
const resumeUploadInput = document.getElementById('resume-upload');
const analyzeResumeBtn = document.getElementById('analyze-resume-btn');

analyzeResumeBtn.addEventListener('click', async () => {
    if (!resumeUploadInput.files.length) {
        alert("Please select a PDF file first");
        return;
    }

    analyzeResumeBtn.disabled = true;
    analyzeResumeBtn.innerText = "Analyzing Resume with AI...";

    const formData = new FormData();
    formData.append("file", resumeUploadInput.files[0]);

    try {
        const res = await fetch(`${API_URL}/analyze-resume`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            },
            body: formData
        });

        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || "Error analyzing resume");
        }

        const generatedQuestions = await res.json();
        if (generatedQuestions.length > 0) {
            questions = generatedQuestions;
            alert(`Resume analyzed! AI generated ${questions.length} personalized questions.`);
            // Auto start session
            startSessionFromQuestions();
        } else {
            alert("No questions could be generated from that resume.");
        }
    } catch (e) {
        alert(e.message);
        if (e.message.includes('authenticate')) {
            logoutBtn.click();
        }
    } finally {
        analyzeResumeBtn.disabled = false;
        analyzeResumeBtn.innerText = "Analyze Resume";
    }
});

// Start Session Helper Function
async function startSessionFromQuestions() {
    try {
        const res = await fetch(`${API_URL}/sessions`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        if (!res.ok) {
            throw new Error("Failed to authenticate session");
        }
        const data = await res.json();
        sessionId = data.id;

        currentQuestionIndex = 0;
        resumeView.classList.add('hidden');
        mockView.classList.add('hidden');
        interviewView.classList.remove('hidden');
        displayQuestion();
    } catch (e) {
        alert("Error starting session: " + e.message);
        if (e.message.includes('authenticate')) {
            logoutBtn.click();
        }
    }
}

// Load Questions
async function loadQuestions(category = "general") {
    try {
        const res = await fetch(`${API_URL}/questions?category=${category}`);
        questions = await res.json();
    } catch (e) {
        console.error("Failed to load questions", e);
    }
}

// Start Standard Session
startBtn.addEventListener('click', async () => {
    await loadQuestions("general");
    if (questions.length === 0) {
        alert("No questions available. Try reloading the page or check backend connection.");
        return;
    }
    await startSessionFromQuestions();
});

function displayQuestion() {
    const q = questions[currentQuestionIndex];
    questionNumber.innerText = currentQuestionIndex + 1;
    questionText.innerText = q.text;

    // Reset state
    currentTranscript = "";
    transcriptBox.value = "";
    transcriptBox.placeholder = "Your answer will appear here...";
    transcriptBox.classList.add('placeholder');
    submitBtn.disabled = true;
    nextBtn.classList.add('hidden');
    finishBtn.classList.add('hidden');
    submitBtn.classList.remove('hidden');
    feedbackPanel.classList.add('hidden');
}

// Speech Recognition
function setupSpeechRecognition() {
    console.log("Setting up Speech Recognition...");
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        console.error("Speech Recognition not supported in this browser.");
        updateRecordingStatus("Error: Browser doesn't support speech recognition.", "var(--danger)");
        recordBtn.disabled = true;
        return;
    }

    try {
        if (recognition) {
            console.log("Closing existing recognition instance...");
            recognition.abort();
        }

        recognition = new SpeechRecognition();
        recognition.continuous = true;
        recognition.interimResults = true;
        recognition.lang = 'en-US';

        recognition.onstart = () => {
            console.log("Speech recognition service has started");
            isRecording = true;
            recordBtn.classList.add('recording');
            updateRecordingStatus("Listening... Speak now", "var(--success)");
        };

        recognition.onresult = (event) => {
            let interimTranscript = '';
            let finalTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; ++i) {
                if (event.results[i].isFinal) {
                    finalTranscript += event.results[i][0].transcript;
                } else {
                    interimTranscript += event.results[i][0].transcript;
                }
            }

            currentTranscript += finalTranscript;
            const display = currentTranscript + interimTranscript;

            if (display.trim().length > 0) {
                transcriptBox.value = display;
                transcriptBox.classList.remove('placeholder');
                submitBtn.disabled = false;
            }
        };

        recognition.onerror = (event) => {
            console.error("Speech recognition error:", event.error, event);

            // Critical handle: if it's already recording or starting, ignore the 'already-started' noise
            if (event.error === 'no-speech') return;

            isRecording = false;
            recordBtn.classList.remove('recording');

            let msg = `Microphone Error: ${event.error}`;
            if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
                msg = "Mic Blocked: Please allow access in your browser settings.";
            } else if (event.error === 'network') {
                msg = "Network Error: Speech recognition requires internet.";
            } else if (event.error === 'aborted') {
                msg = "Recording stopped.";
            }

            updateRecordingStatus(msg, "var(--danger)");
        };

        recognition.onend = () => {
            console.log("Speech recognition service ended");
            if (isRecording) {
                console.log("Attempting to restart recognition...");
                try {
                    recognition.start();
                } catch (e) {
                    console.error("Failed to auto-restart recognition:", e);
                    stopRecording();
                }
            } else {
                recordBtn.classList.remove('recording');
            }
        };
    } catch (e) {
        console.error("Critical Speech Recognition Init Error:", e);
        updateRecordingStatus("Mic initialization failed.", "var(--danger)");
    }
}

function updateRecordingStatus(text, color) {
    if (recordingStatus) {
        recordingStatus.innerText = text;
        recordingStatus.style.color = color || "var(--text-secondary)";
    }
}

function toggleRecording() {
    if (isRecording) {
        stopRecording();
    } else {
        startRecording();
    }
}

async function startRecording() {
    if (!recognition) {
        setupSpeechRecognition();
        if (!recognition) return;
    }

    if (window.location.protocol === 'file:') {
        const warning = document.getElementById('protocol-warning');
        if (warning) warning.classList.remove('hidden');
        return;
    }

    try {
        updateRecordingStatus("Requesting microphone access...", "var(--primary)");

        // Ensure we have permission
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        stream.getTracks().forEach(track => track.stop());

        console.log("Mic permission confirmed, starting recognition...");
        recognition.start();
    } catch (e) {
        console.error("Mic access failed:", e);
        let errorMsg = "Mic Error: " + e.message;
        if (e.name === 'NotAllowedError' || e.name === 'PermissionDeniedError') {
            errorMsg = "Mic Blocked: Please grant permission in the address bar.";
        }
        updateRecordingStatus(errorMsg, "var(--danger)");
    }
}

function stopRecording() {
    isRecording = false;
    if (recognition) {
        try {
            recognition.stop();
        } catch (e) {
            console.warn("Error stopping recognition:", e);
        }
    }
    recordBtn.classList.remove('recording');
    updateRecordingStatus("Click mic to add more", "var(--text-secondary)");
}

recordBtn.addEventListener('click', toggleRecording);

// Submit Answer
submitBtn.addEventListener('click', async () => {
    if (isRecording) stopRecording();
    submitBtn.disabled = true;
    submitBtn.innerText = "Evaluating...";

    const answerToSubmit = transcriptBox.value;

    try {
        const res = await fetch(`${API_URL}/evaluate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                session_id: sessionId,
                question_id: questions[currentQuestionIndex].id,
                answer_text: answerToSubmit
            })
        });

        const evaluation = await res.json();
        displayFeedback(evaluation);

        submitBtn.classList.add('hidden');
        if (currentQuestionIndex < questions.length - 1) {
            nextBtn.classList.remove('hidden');
        } else {
            finishBtn.classList.remove('hidden');
        }
    } catch (e) {
        alert("Error evaluating answer");
        console.error(e);
        submitBtn.disabled = false;
        submitBtn.innerText = "Submit Answer";
    }
});

function displayFeedback(evaluation) {
    const score = evaluation.score;
    feedbackPanel.classList.remove('hidden');
    const detailedFeedbackContainer = document.getElementById('detailed-feedback');
    detailedFeedbackContainer.classList.remove('hidden');

    // Animate score
    let currentScoreDisplay = 0;
    scoreText.innerText = "0%";

    // Clear previous interval if any
    if (window.scoreInterval) clearInterval(window.scoreInterval);

    window.scoreInterval = setInterval(() => {
        if (currentScoreDisplay >= score) {
            clearInterval(window.scoreInterval);
            return;
        }
        currentScoreDisplay++;
        scoreText.innerText = `${currentScoreDisplay}%`;
        scoreCircle.style.background = `conic-gradient(var(--primary) ${currentScoreDisplay}%, transparent 0)`;
    }, 20);

    feedbackText.innerText = evaluation.feedback;

    // Sentiment Badge
    const sentiment = evaluation.sentiment.toLowerCase();
    sentimentBadge.innerText = sentiment;
    sentimentBadge.className = `sentiment-badge sentiment-${sentiment}`;

    // Fill detailed lists
    const fillList = (id, items) => {
        const list = document.getElementById(id);
        list.innerHTML = "";
        if (items && items.length > 0) {
            items.forEach(item => {
                const li = document.createElement('li');
                li.innerText = item;
                list.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.innerHTML = "<em>No specific details available for this section.</em>";
            list.appendChild(li);
        }
    };

    fillList('mistakes-list', evaluation.mistakes);
    fillList('improvements-list', evaluation.improvement_suggestions);
    fillList('solutions-list', evaluation.correct_solutions);
    fillList('explanations-list', evaluation.explanations);
    fillList('next-steps-list', evaluation.next_steps);
}

nextBtn.addEventListener('click', () => {
    currentQuestionIndex++;
    displayQuestion();
});

finishBtn.addEventListener('click', () => {
    alert("Interview Complete! Good job.");
    location.reload(); // Simple reset for now
});

// ==========================================
// BACKGROUND MANAGEMENT
// ==========================================
const backgrounds = {
    'dashboard-view': 'app_background_main',
    'resume-view': 'app_background_resume',
    'mock-view': 'app_background_main',
    'aptitude-view': 'app_background_aptitude',
    'interview-view': 'app_background_main',
    'aptitude-test-view': 'app_background_aptitude'
};

function updateBackground(viewId) {
    const bgDiv = document.getElementById('app-background');
    if (!bgDiv) return;

    // Set a class on body to trigger the CSS background-image
    document.body.className = `bg-${viewId}`;
    console.log(`Switching background for view: ${viewId}`);
}

// ==========================================
// APTITUDE TEST LOGIC (REVERTED UI)
// ==========================================
const startAptitudeBtn = document.getElementById('start-aptitude-btn');
const aptitudeQuestionsList = document.getElementById('aptitude-questions-list');
const submitAptitudeBtn = document.getElementById('submit-aptitude-btn');
const topicSearch = document.getElementById('topic-search');
const topicList = document.getElementById('topic-list');
const aptitudeQuestionsContainer = document.getElementById('aptitude-questions-container');
const aptitudeReportView = document.getElementById('aptitude-report-view');
let currentAptitudeTestId = null;
let currentAptitudeQuestions = [];
let allTopics = [];
let selectedTopic = null;

async function fetchTopics() {
    try {
        const res = await fetch(`${API_URL}/aptitude/topics`);
        allTopics = await res.json();
        renderTopics(allTopics);
    } catch (e) {
        console.error("Error fetching topics:", e);
    }
}

function renderTopics(topics) {
    if (!topicList) return;
    topicList.innerHTML = '';
    topics.forEach(topic => {
        const div = document.createElement('div');
        div.className = 'topic-card';
        div.innerText = topic;
        div.onclick = () => selectTopic(topic, div);
        topicList.appendChild(div);
    });
}

function selectTopic(topic, element) {
    selectedTopic = topic;
    document.querySelectorAll('.topic-card').forEach(el => el.classList.remove('selected'));
    element.classList.add('selected');
    startAptitudeBtn.disabled = false;
    startAptitudeBtn.innerText = `Start ${topic} Test`;
}

if (topicSearch) {
    topicSearch.addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        const filtered = allTopics.filter(t => t.toLowerCase().includes(term));
        renderTopics(filtered);
    });
}

startAptitudeBtn.addEventListener('click', async () => {
    if (!selectedTopic) return;

    startAptitudeBtn.disabled = true;
    startAptitudeBtn.innerText = "Generating Questions...";

    try {
        const res = await fetch(`${API_URL}/aptitude/start?topic=${encodeURIComponent(selectedTopic)}`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (res.ok) {
            const data = await res.json();
            currentAptitudeTestId = data.test_id;
            currentAptitudeQuestions = data.questions;

            renderAptitudeQuestions();

            showView('aptitude-test-view');
            aptitudeQuestionsContainer.classList.remove('hidden');
            aptitudeReportView.classList.add('hidden');
            document.getElementById('aptitude-topic-title').innerText = selectedTopic;
        }
    } catch (e) {
        alert("Error starting test");
    } finally {
        startAptitudeBtn.disabled = false;
        startAptitudeBtn.innerText = `Start ${selectedTopic} Test`;
    }
});

function renderAptitudeQuestions() {
    aptitudeQuestionsList.innerHTML = '';
    currentAptitudeQuestions.forEach((q, index) => {
        const div = document.createElement('div');
        div.className = 'aptitude-question-card';

        let optionsHtml = '';
        if (q.options && Array.isArray(q.options)) {
            optionsHtml = q.options.map((opt, i) => `
                <label class="mcq-option">
                    <input type="radio" name="question-${index}" value="${opt}">
                    <span class="option-text">${opt}</span>
                </label>
            `).join('');
        }

        div.innerHTML = `
            <h4 class="question-text">Q${index + 1}: ${q.question || q}</h4>
            <div class="options-container">
                ${optionsHtml || `<textarea class="aptitude-answer-input" data-question-index="${index}" placeholder="Type your answer here..."></textarea>`}
            </div>
        `;
        aptitudeQuestionsList.appendChild(div);
    });
}

submitAptitudeBtn.addEventListener('click', async () => {
    const answers = {};

    currentAptitudeQuestions.forEach((q, index) => {
        const questionText = q.question || q;
        const selectedOption = document.querySelector(`input[name="question-${index}"]:checked`);
        const textInput = document.querySelector(`.aptitude-answer-input[data-question-index="${index}"]`);

        if (selectedOption) {
            answers[questionText] = selectedOption.value;
        } else if (textInput) {
            answers[questionText] = textInput.value;
        } else {
            answers[questionText] = ""; // Unanswered
        }
    });

    submitAptitudeBtn.disabled = true;
    submitAptitudeBtn.innerText = "Evaluating...";

    try {
        const res = await fetch(`${API_URL}/aptitude/evaluate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                test_id: currentAptitudeTestId,
                topic: selectedTopic,
                answers
            })
        });

        if (res.ok) {
            const report = await res.json();
            displayAptitudeReport(report);
        }
    } catch (e) {
        alert("Error submitting test");
    } finally {
        submitAptitudeBtn.disabled = false;
        submitAptitudeBtn.innerText = "Submit Answers";
    }
});

function displayAptitudeReport(report) {
    aptitudeQuestionsContainer.classList.add('hidden');
    aptitudeReportView.classList.remove('hidden');

    document.getElementById('report-topic').innerText = selectedTopic;
    const correctCount = report.evaluations.filter(e => e.isCorrect).length;
    document.getElementById('correct-count').innerText = correctCount;

    // Detailed Result Badge
    const resultBadge = document.createElement('div');
    resultBadge.className = correctCount >= 7 ? 'result-badge pass' : 'result-badge fail';
    resultBadge.innerText = correctCount >= 7 ? 'PASSED' : 'FAILED';

    // Simple Score Display
    const txt = document.getElementById('aptitude-score-text');
    txt.innerText = `${report.score * 10}%`; // Assuming 10 questions, score 0-10

    // List evaluations
    const list = document.getElementById('aptitude-feedback-list');
    list.innerHTML = '';

    // Add Summary Card
    const summaryDiv = document.createElement('div');
    summaryDiv.className = 'report-summary-card';
    summaryDiv.innerHTML = `
        <h3>Overall Result: ${correctCount >= 7 ? '<span class="text-success">Pass</span>' : '<span class="text-danger">Fail</span>'}</h3>
        <p>You answered ${correctCount} out of ${report.evaluations.length} questions correctly.</p>
    `;
    list.appendChild(summaryDiv);

    report.evaluations.forEach(ev => {
        const div = document.createElement('div');
        div.className = `eval-card-mcq ${ev.isCorrect ? 'correct' : 'incorrect'}`;
        div.innerHTML = `
            <div class="eval-header">
                <span class="status-icon">${ev.isCorrect ? '✅' : '❌'}</span>
                <h4>${ev.questionText}</h4>
            </div>
            <div class="eval-body">
                <p><strong>Your Answer:</strong> <span class="${ev.isCorrect ? 'text-success' : 'text-danger'}">${ev.userAnswer || 'No answer selected'}</span></p>
                ${!ev.isCorrect ? `<p><strong>Correct Answer:</strong> <span class="text-success">${ev.correctAnswer}</span></p>` : ''}
                <div class="explanation-box">
                    <strong>Explanation:</strong>
                    <p>${ev.explanation}</p>
                </div>
            </div>
        `;
        list.appendChild(div);
    });
}

// Global exposure for HTML onclick
window.showView = showView;

// Initial update
updateBackground('dashboard-view');
fetchTopics();

// Integrated showView with background switching
function showView(viewId) {
    document.querySelectorAll('.view').forEach(v => v.classList.add('hidden'));
    const target = document.getElementById(viewId);
    if (target) {
        target.classList.remove('hidden');
        updateBackground(viewId);
    }
}

init();
