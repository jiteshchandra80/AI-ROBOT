document.addEventListener('DOMContentLoaded', () => {
    const editorContainer = document.getElementById('monaco-editor-container');
    const consoleOutput = document.getElementById('console-output');
    const runBtn = document.getElementById('run-code-btn');
    const submitBtn = document.getElementById('submit-code-btn');

    if (!editorContainer) return;

    // Load Monaco Editor
    require.config({ paths: { vs: 'https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.48.0/min/vs' } });
    require(['vs/editor/editor.main'], function () {
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        
        window.editor = monaco.editor.create(editorContainer, {
            value: starterCode,
            language: 'python',
            theme: isDark ? 'vs-dark' : 'vs',
            automaticLayout: true,
            fontSize: 14,
            minimap: { enabled: false },
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            tabSize: 4
        });
    });

    // Handle Theme Change
    window.addEventListener('themeChanged', (e) => {
        if (window.editor) {
            const newTheme = e.detail.theme === 'dark' ? 'vs-dark' : 'vs';
            monaco.editor.setTheme(newTheme);
        }
    });

    // Run Code
    async function runCode() {
        if (!window.editor) return;
        const code = window.editor.getValue();
        
        consoleOutput.textContent = "Compiling and running test cases. Please wait...";
        consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-warning small overflow-auto";
        runBtn.disabled = true;
        submitBtn.disabled = true;

        try {
            const response = await fetch(`/coding/challenge/${challengeId}/run`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code })
            });
            const data = await response.json();
            
            runBtn.disabled = false;
            submitBtn.disabled = false;

            if (data.error) {
                consoleOutput.textContent = `Error: ${data.error}`;
                consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-danger small overflow-auto";
                return;
            }

            consoleOutput.textContent = data.output;
            if (data.passed === data.total && data.total > 0) {
                consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-success small overflow-auto";
            } else {
                consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-danger small overflow-auto";
            }
        } catch (err) {
            runBtn.disabled = false;
            submitBtn.disabled = false;
            consoleOutput.textContent = "Network error compiling solution.";
            consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-danger small overflow-auto";
        }
    }

    // Submit Code
    async function submitCode() {
        if (!window.editor) return;
        if (!confirm("Are you sure you want to submit your solution for official AI review?")) return;

        const code = window.editor.getValue();
        
        consoleOutput.textContent = "Running tests & launching staff-level AI code review. This may take 5-10 seconds...";
        consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-info small overflow-auto";
        runBtn.disabled = true;
        submitBtn.disabled = true;

        try {
            const response = await fetch(`/coding/challenge/${challengeId}/submit`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code })
            });
            const data = await response.json();
            
            runBtn.disabled = false;
            submitBtn.disabled = false;

            if (data.status === 'success') {
                window.location.href = data.redirect_url;
            } else {
                consoleOutput.textContent = `Error: ${data.error || 'Submission failed'}`;
                consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-danger small overflow-auto";
            }
        } catch (err) {
            runBtn.disabled = false;
            submitBtn.disabled = false;
            consoleOutput.textContent = "Network error submitting solution.";
            consoleOutput.className = "flex-grow-1 m-0 p-3 rounded text-danger small overflow-auto";
        }
    }

    runBtn.addEventListener('click', runCode);
    submitBtn.addEventListener('click', submitCode);
});
