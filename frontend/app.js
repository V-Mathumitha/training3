const analyzeBtn = document.getElementById('analyze-btn');
const codeInput = document.getElementById('code-input');
const phaseAst = document.getElementById('phase-ast');
const phaseInitial = document.getElementById('phase-initial');
const phaseReflect = document.getElementById('phase-reflect');

const placeholderState = document.querySelector('.placeholder-state');
const astContainer = document.getElementById('ast-container');
const astList = document.getElementById('ast-list');
const initialContainer = document.getElementById('initial-container');
const initialMarkdown = document.getElementById('initial-markdown');
const refineContainer = document.getElementById('refine-container');
const refineMarkdown = document.getElementById('refine-markdown');

analyzeBtn.addEventListener('click', async () => {
    const code = codeInput.value;
    if (!code.trim()) {
        alert('Please enter some Python code.');
        return;
    }

    // Reset UI
    analyzeBtn.classList.add('loading');
    analyzeBtn.disabled = true;
    placeholderState.classList.add('hidden');
    
    astContainer.classList.add('hidden');
    initialContainer.classList.add('hidden');
    refineContainer.classList.add('hidden');
    
    astList.innerHTML = '';
    initialMarkdown.innerHTML = '';
    refineMarkdown.innerHTML = '';

    setPhasesReset();
    
    // Add pulsing animation to represent backend processing
    phaseAst.classList.add('pulsing');
    phaseInitial.classList.add('pulsing');
    phaseReflect.classList.add('pulsing');

    try {
        const response = await fetch('http://127.0.0.1:8000/api/review', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ code })
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Failed to fetch review');
        }

        const data = await response.json();

        // Stop pulsing
        phaseAst.classList.remove('pulsing');
        phaseInitial.classList.remove('pulsing');
        phaseReflect.classList.remove('pulsing');

        // Reveal findings sequentially for dramatic effect
        // 1. AST
        setPhaseActive(phaseAst);
        setPhaseCompleted(phaseAst);
        astContainer.classList.remove('hidden');
        data.ast_findings.forEach(finding => {
            const li = document.createElement('li');
            li.textContent = finding;
            if (finding.includes('successful')) {
                li.classList.add('success');
            }
            astList.appendChild(li);
        });

        // 2. Initial Review
        setPhaseActive(phaseInitial);
        await sleep(600);
        setPhaseCompleted(phaseInitial);
        initialContainer.classList.remove('hidden');
        initialMarkdown.innerHTML = marked.parse(data.initial_review);
        
        // 3. Refine
        setPhaseActive(phaseReflect);
        await sleep(1000); 
        
        setPhaseCompleted(phaseReflect);
        refineContainer.classList.remove('hidden');
        refineMarkdown.innerHTML = marked.parse(data.reflected_review);
        
        // Scroll to bottom slowly
        refineContainer.scrollIntoView({ behavior: 'smooth', block: 'start' });

    } catch (error) {
        alert('Error: ' + error.message);
        setPhasesReset();
        placeholderState.classList.remove('hidden');
    } finally {
        analyzeBtn.classList.remove('loading');
        analyzeBtn.disabled = false;
        phaseAst.classList.remove('pulsing');
        phaseInitial.classList.remove('pulsing');
        phaseReflect.classList.remove('pulsing');
    }
});

function setPhaseActive(element) {
    document.querySelectorAll('.phase').forEach(el => el.classList.remove('active'));
    element.classList.add('active');
}

function setPhaseCompleted(element) {
    element.classList.remove('active');
    element.classList.add('completed');
}

function setPhasesReset() {
    document.querySelectorAll('.phase').forEach(el => {
        el.classList.remove('active');
        el.classList.remove('completed');
        el.classList.remove('pulsing');
    });
}

function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
