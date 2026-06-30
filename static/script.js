/**
 * script.js
 * ---------
 * Frontend logic for the Resume Screening homepage:
 * - Drag and drop file upload
 * - Display selected filenames
 * - Clear form
 * - Animated progress bar during analysis
 */

(function () {
    "use strict";

    // DOM elements
    const form = document.getElementById("analyzeForm");
    const dropZone = document.getElementById("dropZone");
    const fileInput = document.getElementById("resumeInput");
    const fileList = document.getElementById("fileList");
    const clearBtn = document.getElementById("clearBtn");
    const analyzeBtn = document.getElementById("analyzeBtn");
    const progressContainer = document.getElementById("progressContainer");
    const progressBar = document.getElementById("progressBar");
    const progressPercent = document.getElementById("progressPercent");
    const jobDescription = document.getElementById("job_description");

    // Store selected files (File objects) because input.files is read-only
    let selectedFiles = [];

    const ALLOWED_EXTENSIONS = [".pdf", ".docx"];

    /**
     * Check if a filename has an allowed extension.
     */
    function isAllowedFile(filename) {
        const lower = filename.toLowerCase();
        return ALLOWED_EXTENSIONS.some(function (ext) {
            return lower.endsWith(ext);
        });
    }

    /**
     * Rebuild the visible file list in the UI.
     */
    function renderFileList() {
        fileList.innerHTML = "";

        selectedFiles.forEach(function (file, index) {
            const li = document.createElement("li");
            li.className = "file-item";

            const nameSpan = document.createElement("span");
            nameSpan.className = "file-item-name";
            nameSpan.innerHTML = "📄 " + escapeHtml(file.name);

            const removeBtn = document.createElement("button");
            removeBtn.type = "button";
            removeBtn.className = "file-item-remove";
            removeBtn.title = "Remove file";
            removeBtn.textContent = "✕";
            removeBtn.addEventListener("click", function () {
                removeFile(index);
            });

            li.appendChild(nameSpan);
            li.appendChild(removeBtn);
            fileList.appendChild(li);
        });
    }

    /**
     * Prevent XSS when showing filenames in HTML.
     */
    function escapeHtml(text) {
        const div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Sync selected files back to the hidden file input using DataTransfer.
     */
    function syncFileInput() {
        const dataTransfer = new DataTransfer();
        selectedFiles.forEach(function (file) {
            dataTransfer.items.add(file);
        });
        fileInput.files = dataTransfer.files;
    }

    /**
     * Add new files, skipping duplicates and invalid formats.
     */
    function addFiles(fileArray) {
        const rejected = [];

        fileArray.forEach(function (file) {
            if (!isAllowedFile(file.name)) {
                rejected.push(file.name);
                return;
            }

            const alreadyAdded = selectedFiles.some(function (existing) {
                return existing.name === file.name && existing.size === file.size;
            });

            if (!alreadyAdded) {
                selectedFiles.push(file);
            }
        });

        if (rejected.length > 0) {
            alert(
                "Unsupported file format:\n" +
                rejected.join("\n") +
                "\n\nPlease upload PDF or DOCX files only."
            );
        }

        syncFileInput();
        renderFileList();
    }

    /**
     * Remove a file from the selection by index.
     */
    function removeFile(index) {
        selectedFiles.splice(index, 1);
        syncFileInput();
        renderFileList();
    }

    /**
     * Clear the entire form.
     */
    function clearForm() {
        selectedFiles = [];
        syncFileInput();
        renderFileList();
        jobDescription.value = "";
        hideProgress();
    }

    /**
     * Show and animate the progress bar while the form submits.
     */
    function showProgress() {
        progressContainer.classList.remove("hidden");
        analyzeBtn.disabled = true;
        progressBar.style.width = "0%";
        progressPercent.textContent = "0%";

        let progress = 0;
        const interval = setInterval(function () {
            // Move quickly at first, slow down near 90% (real submit finishes the rest)
            if (progress < 90) {
                progress += Math.random() * 12;
                if (progress > 90) progress = 90;
                progressBar.style.width = progress + "%";
                progressPercent.textContent = Math.round(progress) + "%";
            }
        }, 200);

        // Store interval id so we can clear it if needed
        form.dataset.progressInterval = interval;
    }

    function hideProgress() {
        progressContainer.classList.add("hidden");
        analyzeBtn.disabled = false;
        if (form.dataset.progressInterval) {
            clearInterval(Number(form.dataset.progressInterval));
        }
    }

    // ---------- Event Listeners ----------

    // Click drop zone to open file picker
    dropZone.addEventListener("click", function () {
        fileInput.click();
    });

    // File picker change
    fileInput.addEventListener("change", function () {
        addFiles(Array.from(fileInput.files));
    });

    // Drag and drop events
    dropZone.addEventListener("dragover", function (event) {
        event.preventDefault();
        dropZone.classList.add("drag-over");
    });

    dropZone.addEventListener("dragleave", function () {
        dropZone.classList.remove("drag-over");
    });

    dropZone.addEventListener("drop", function (event) {
        event.preventDefault();
        dropZone.classList.remove("drag-over");
        addFiles(Array.from(event.dataTransfer.files));
    });

    // Clear button
    clearBtn.addEventListener("click", clearForm);

    // Form validation and progress on submit
    form.addEventListener("submit", function (event) {
        const description = jobDescription.value.trim();

        if (!description) {
            event.preventDefault();
            alert("Please enter a job description before analyzing.");
            jobDescription.focus();
            return;
        }

        if (selectedFiles.length === 0) {
            event.preventDefault();
            alert("Please upload at least one resume (PDF or DOCX).");
            return;
        }

        showProgress();
    });
})();
