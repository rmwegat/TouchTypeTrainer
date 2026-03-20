import re

with open('img/QWERTY_English_Layout.txt', 'r') as f:
    qwerty = f.read().strip().replace('\n', '').replace('\r', '')
    
with open('img/QWERTZ_German_Layout.txt', 'r') as f:
    qwertz = f.read().strip().replace('\n', '').replace('\r', '')

with open('script.js', 'r') as f:
    content = f.read()

# Replace everything from the top until the empty line or variable declaration starts
# We'll just replace the whole file. It is safer to rewrite script.js
base_code = f"""const qwertyBase64 = "{qwerty}";
const qwertzBase64 = "{qwertz}";

const wordsEl = document.getElementById('words');
const wpmEl = document.getElementById('wpm');
const accuracyEl = document.getElementById('accuracy');
const languageSelect = document.getElementById('language');
const keyboardLayoutSelect = document.getElementById('keyboard-layout');
const keyboardImg = document.getElementById('keyboard-img');
const startBtn = document.getElementById('start-btn');
const stopBtn = document.getElementById('stop-btn');
const clockEl = document.getElementById('clock');

let words = [];
let currentWordIndex = 0;
let currentLetterIndex = 0;
let correctChars = 0;
let incorrectChars = 0;
let startTime;
let timer;
let gameActive = false;

const germanWords = ["der", "die", "das", "und", "in", "zu", "den", "von", "sich", "ist", "mit", "dem", "nicht", "für", "es", "ein", "ich", "als", "auch", "auf", "dass", "an", "aus", "sind", "nach", "wie", "bei", "er", "hat", "eine"];
const englishWords = ["the", "be", "of", "and", "a", "to", "in", "he", "have", "it", "that", "for", "they", "I", "with", "as", "not", "on", "she", "at", "by", "this", "we", "you", "do", "but", "from", "or", "which", "one"];

function setLanguage() {{
    const language = languageSelect.value;
    words = language === 'de' ? germanWords : englishWords;
    if (!gameActive) {{
        generateWords();
    }}
}}

function setKeyboardLayout() {{
    const layout = keyboardLayoutSelect.value;
    keyboardImg.src = layout === 'qwertz' ? `data:image/png;base64,${{qwertzBase64}}` : `data:image/png;base64,${{qwertyBase64}}`;
}}

function generateWords() {{
    if (!wordsEl) return;
    wordsEl.innerHTML = '';
    for (let i = 0; i < 50; i++) {{
        const wordSpan = document.createElement('span');
        wordSpan.classList.add('word');
        const word = words[Math.floor(Math.random() * words.length)];
        for (const letter of word) {{
            const letterSpan = document.createElement('span');
            letterSpan.classList.add('letter', 'untyped');
            letterSpan.textContent = letter;
            wordSpan.appendChild(letterSpan);
        }}
        // Add a space after each word
        const spaceSpan = document.createElement('span');
        spaceSpan.classList.add('letter', 'untyped');
        spaceSpan.innerHTML = '&nbsp;';
        wordSpan.appendChild(spaceSpan);
        wordsEl.appendChild(wordSpan);
    }}
}}

function startGame() {{
    if (gameActive) return;
    gameActive = true;
    startTime = new Date();
    correctChars = 0;
    incorrectChars = 0;
    currentWordIndex = 0;
    currentLetterIndex = 0;
    wpmEl.textContent = '';
    accuracyEl.textContent = '';
    clockEl.textContent = '0s';
    generateWords();
    document.addEventListener('keydown', handleKeyPress);
    timer = setInterval(updateClock, 1000);
}}

function stopGame() {{
    if (!gameActive) return;
    gameActive = false;
    clearInterval(timer);
    document.removeEventListener('keydown', handleKeyPress);
    calculateResults();
}}

function updateClock() {{
    if (!gameActive) return;
    const elapsedTime = Math.floor((new Date() - startTime) / 1000);
    clockEl.textContent = `${{elapsedTime}}s`;
}}

function handleKeyPress(e) {{
    if (!gameActive) return;

    const wordNodes = Array.from(wordsEl.querySelectorAll('.word'));
    const currentWordNode = wordNodes[currentWordIndex];
    if (!currentWordNode) return;

    const letterNodes = Array.from(currentWordNode.querySelectorAll('.letter'));

    if (e.key === ' ') {{
        e.preventDefault();
        if (currentLetterIndex > 0) {{ // Move to next word only if we are not at the start of a word
            currentWordIndex++;
            currentLetterIndex = 0;
            if (currentWordIndex >= wordNodes.length) {{
                stopGame(); // End game if all words are typed
            }}
        }}
        return;
    }}

    if (e.key.length > 1) return; // Ignore keys like Shift, Ctrl, etc.

    const currentLetterNode = letterNodes[currentLetterIndex];
    if (!currentLetterNode) return;

    if (e.key === currentLetterNode.textContent) {{
        currentLetterNode.classList.remove('untyped', 'incorrect');
        currentLetterNode.classList.add('correct');
        correctChars++;
    }} else {{
        currentLetterNode.classList.remove('untyped', 'correct');
        currentLetterNode.classList.add('incorrect');
        incorrectChars++;
    }}

    currentLetterIndex++;
}}

function calculateResults() {{
    const endTime = new Date();
    const timeDiff = (endTime - startTime) / 1000 / 60; // in minutes
    if (timeDiff === 0) return;
    
    const totalChars = correctChars + incorrectChars;
    const wpm = Math.round((correctChars / 5) / timeDiff);
    const accuracy = totalChars > 0 ? Math.round((correctChars / totalChars) * 100) : 0;

    wpmEl.textContent = `WPM: ${{wpm}}`;
    accuracyEl.textContent = `Accuracy: ${{accuracy}}%`;
}}

languageSelect.addEventListener('change', setLanguage);
keyboardLayoutSelect.addEventListener('change', setKeyboardLayout);
startBtn.addEventListener('click', startGame);
stopBtn.addEventListener('click', stopGame);

// Initial setup
setLanguage();
setKeyboardLayout();
"""

with open('script.js', 'w') as f:
    f.write(base_code)
