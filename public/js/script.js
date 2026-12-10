document.addEventListener("DOMContentLoaded", function () {
    initThemeToggle();
    initRolePills();
    initFileDropzone();
    initFormSubmitState();
    initSkillFilterTabs();
    initExtractedTextTools();
    scrollToResultsIfPresent();
});

function initThemeToggle() {
    const root = document.documentElement;
    const toggleBtn = document.getElementById("themeToggle");
    const savedTheme = localStorage.getItem("resumeiq_theme");

    if (savedTheme === "dark" || savedTheme === "light") {
        root.setAttribute("data-theme", savedTheme);
    } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
        root.setAttribute("data-theme", "dark");
    }

    if (!toggleBtn) return;

    toggleBtn.addEventListener("click", function () {
        const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
        const next = current === "dark" ? "light" : "dark";
        root.setAttribute("data-theme", next);
        localStorage.setItem("resumeiq_theme", next);
    });
}

function initRolePills() {
    const pills = document.querySelectorAll(".role-pill");
    const select = document.getElementById("target_role");
    if (!pills.length || !select) return;

    pills.forEach(function (pill) {
        pill.addEventListener("click", function () {
            const role = pill.getAttribute("data-role");
            if (!role) return;

            select.value = role;

            pills.forEach(function (btn) {
                const selected = btn === pill;
                btn.classList.toggle("is-selected", selected);
                btn.setAttribute("aria-pressed", String(selected));
            });
        });
    });
}

function initFileDropzone() {
    const dropzone = document.getElementById("dropzone");
    const fileInput = document.getElementById("resumeFile");
    const fileName = document.getElementById("fileName");

    if (!dropzone || !fileInput || !fileName) return;

    function updateFileUI(file) {
        if (!file) {
            dropzone.classList.remove("has-file");
            fileName.textContent = "No file selected · PDF or DOCX";
            return;
        }

        const sizeKB = Math.max(1, Math.round(file.size / 1024));
        const sizeLabel = sizeKB >= 1024 ? (file.size / (1024 * 1024)).toFixed(2) + " MB" : sizeKB + " KB";
        dropzone.classList.add("has-file");
        fileName.textContent = file.name + " (" + sizeLabel + ")";
    }

    fileInput.addEventListener("change", function () {
        updateFileUI(fileInput.files && fileInput.files[0] ? fileInput.files[0] : null);
    });

    ["dragenter", "dragover"].forEach(function (eventName) {
        dropzone.addEventListener(eventName, function (event) {
            event.preventDefault();
            dropzone.classList.add("is-dragover");
        });
    });

    ["dragleave", "drop"].forEach(function (eventName) {
        dropzone.addEventListener(eventName, function (event) {
            event.preventDefault();
            dropzone.classList.remove("is-dragover");
        });
    });

    dropzone.addEventListener("drop", function (event) {
        const files = event.dataTransfer && event.dataTransfer.files;
        if (!files || !files.length) return;

        const dt = new DataTransfer();
        dt.items.add(files[0]);
        fileInput.files = dt.files;
        updateFileUI(files[0]);
    });
}

function initFormSubmitState() {
    const form = document.getElementById("analyzeForm");
    const submitBtn = document.getElementById("submitBtn");
    const fileInput = document.getElementById("resumeFile");

    if (!form || !submitBtn || !fileInput) return;

    form.addEventListener("submit", function () {
        if (!fileInput.files || !fileInput.files.length) return;
        const label = submitBtn.querySelector(".btn-label");
        if (label) {
            label.textContent = "Analyzing Resume…";
        }
        submitBtn.classList.add("is-loading");
    });
}

function initSkillFilterTabs() {
    const tabs = document.querySelectorAll(".filter-tab");
    const matrix = document.getElementById("skillMatrix");
    if (!tabs.length || !matrix) return;

    const cols = matrix.querySelectorAll(".matrix-col");

    tabs.forEach(function (tab) {
        tab.addEventListener("click", function () {
            const filter = tab.getAttribute("data-filter");

            tabs.forEach(function (t) {
                t.classList.toggle("is-active", t === tab);
            });

            cols.forEach(function (col) {
                const group = col.getAttribute("data-group");
                const visible = filter === "all" || filter === group;
                col.classList.toggle("is-hidden", !visible);
            });

            matrix.classList.toggle("single-col", filter !== "all");
        });
    });
}

function initExtractedTextTools() {
    const pre = document.getElementById("extractedTextPre");
    const stats = document.getElementById("textStats");
    const copyBtn = document.getElementById("copyTextBtn");

    if (!pre) return;

    const rawText = pre.textContent || "";
    if (stats) {
        const words = rawText.trim() ? rawText.trim().split(/\s+/).length : 0;
        const lines = rawText.trim() ? rawText.trim().split(/\r?\n/).length : 0;
        stats.textContent = words + " words · " + lines + " lines";
    }

    if (copyBtn) {
        copyBtn.addEventListener("click", function () {
            if (!navigator.clipboard) return;
            navigator.clipboard.writeText(rawText).then(function () {
                const original = copyBtn.textContent;
                copyBtn.textContent = "Copied!";
                setTimeout(function () {
                    copyBtn.textContent = original;
                }, 1600);
            });
        });
    }
}

function scrollToResultsIfPresent() {
    const results = document.getElementById("results");
    if (!results) return;

    setTimeout(function () {
        results.scrollIntoView({ behavior: "smooth", block: "start" });
    }, 150);
}
