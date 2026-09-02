const API_URL = "https://aksh-passport-photo-maker.onrender.com";

let selectedFile = null;
let selectedBackground = "white";
let selectedCount = 3;
let resultData = null;

// ============================================================
// ELEMENTS
// ============================================================

const uploadBox = document.getElementById("uploadBox");
const photoInput = document.getElementById("photoInput");
const uploadBtn = document.getElementById("uploadBtn");
const fileName = document.getElementById("fileName");
const processBtn = document.getElementById("processBtn");
const downloadBtn = document.getElementById("downloadBtn");
const resetBtn = document.getElementById("resetBtn");
const previewStatus = document.getElementById("previewStatus");
const previewArea = document.getElementById("previewArea");
const emptyPreview = document.getElementById("emptyPreview");
const sheetPreview = document.getElementById("sheetPreview");
const sheet = document.getElementById("sheet");

// ============================================================
// RESET / CREATE ANOTHER PHOTO
// ============================================================

function resetPhotoMaker() {

    selectedFile = null;
    resultData = null;

    if (photoInput) {
        photoInput.value = "";
    }

    if (fileName) {
        fileName.textContent = "";
    }

    if (processBtn) {
        processBtn.disabled = true;
    }

    if (downloadBtn) {
        downloadBtn.disabled = true;
        downloadBtn.dataset.url = "";
    }

    if (emptyPreview) {
        emptyPreview.style.display = "";
    }

    if (sheetPreview) {
        sheetPreview.classList.add("hidden");
    }

    if (sheet) {
        sheet.innerHTML = "";
    }

    setStatus("Upload a photo to create a new passport photo.", "");

    if (uploadBox) {
        uploadBox.classList.remove("dragover");
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

if (resetBtn) {
    resetBtn.addEventListener("click", resetPhotoMaker);
}

// ============================================================
// STATUS
// ============================================================

function setStatus(message, type = "") {
    if (!previewStatus) return;

    previewStatus.textContent = message;
    previewStatus.className = `preview-status ${type}`;
}

// ============================================================
// FILE HANDLING
// ============================================================

function handleFile(file) {
    if (!file) return;

    if (!file.type.startsWith("image/")) {
        setStatus("Please select a valid JPG or PNG image.", "error");
        return;
    }

    selectedFile = file;

    if (fileName) {
        fileName.textContent = file.name;
    }

    if (processBtn) {
        processBtn.disabled = false;
    }

    setStatus("Photo selected — ready to create.", "success");

    showOriginalPreview(file);
}

function showOriginalPreview(file) {
    const reader = new FileReader();

    reader.onload = function (event) {
        if (emptyPreview) {
            emptyPreview.style.display = "none";
        }

        if (sheetPreview) {
            sheetPreview.classList.remove("hidden");
        }

        if (sheet) {
            sheet.innerHTML = "";

            const wrapper = document.createElement("div");
            wrapper.className = "photo-preview-wrapper";

            const img = document.createElement("img");
            img.src = event.target.result;
            img.alt = "Selected photo";
            img.className = "passport-preview-image";

            wrapper.appendChild(img);
            sheet.appendChild(wrapper);
        }
    };

    reader.readAsDataURL(file);
}

// ============================================================
// UPLOAD BUTTON
// ============================================================

if (uploadBtn && photoInput) {
    uploadBtn.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();
        photoInput.click();
    });
}

if (uploadBox && photoInput) {
    uploadBox.addEventListener("click", (event) => {
        if (event.target === uploadBtn) return;
        photoInput.click();
    });
}

if (photoInput) {
    photoInput.addEventListener("change", (event) => {
        handleFile(event.target.files[0]);
    });
}

// ============================================================
// DRAG & DROP
// ============================================================

if (uploadBox) {
    uploadBox.addEventListener("dragover", (event) => {
        event.preventDefault();
        uploadBox.classList.add("dragover");
    });

    uploadBox.addEventListener("dragleave", () => {
        uploadBox.classList.remove("dragover");
    });

    uploadBox.addEventListener("drop", (event) => {
        event.preventDefault();
        uploadBox.classList.remove("dragover");

        const file = event.dataTransfer.files[0];
        handleFile(file);
    });
}

// ============================================================
// BACKGROUND SELECTION
// ============================================================

document.querySelectorAll("[data-background]").forEach((button) => {
    button.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();

        document
            .querySelectorAll("[data-background]")
            .forEach((btn) => btn.classList.remove("active"));

        button.classList.add("active");

        selectedBackground = button.dataset.background;

        setStatus(
            `Background selected: ${
                selectedBackground === "white" ? "White" : "Blue"
            }.`
        );
    });
});

// ============================================================
// PHOTO COUNT SELECTION
// ============================================================

document.querySelectorAll("[data-count]").forEach((button) => {
    button.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();

        document
            .querySelectorAll("[data-count]")
            .forEach((btn) => btn.classList.remove("active"));

        button.classList.add("active");

        selectedCount = Number(button.dataset.count);

        setStatus(
            `${selectedCount} photos selected for the 4 × 6 sheet.`
        );
    });
});

// ============================================================
// RENDER GENERATED SHEET
// ============================================================

function showGeneratedSheet(sheetURL) {
    if (emptyPreview) {
        emptyPreview.style.display = "none";
    }

    if (sheetPreview) {
        sheetPreview.classList.remove("hidden");
    }

    if (!sheet) return;

    sheet.innerHTML = "";

    const wrapper = document.createElement("div");
    wrapper.className = "generated-sheet-wrapper";

    wrapper.style.width = "100%";
    wrapper.style.height = "100%";
    wrapper.style.boxSizing = "border-box";
    wrapper.style.display = "flex";
    wrapper.style.flexDirection = "column";
    wrapper.style.alignItems = "center";
    wrapper.style.justifyContent = "center";
    wrapper.style.overflow = "auto";

    const title = document.createElement("div");
    title.className = "generated-title";
    title.textContent =
        `${selectedCount} passport photos • 4 × 6 inch • 600 DPI`;

    const img = document.createElement("img");

    img.src = `${sheetURL}?t=${Date.now()}`;
    img.alt = `4x6 sheet with ${selectedCount} passport photos`;
    img.className = "generated-sheet-image";

    img.style.display = "block";
    img.style.width = "auto";
    img.style.height = "auto";
    img.style.maxWidth = "100%";
    img.style.maxHeight = "calc(100% - 42px)";
    img.style.objectFit = "contain";
    img.style.objectPosition = "center center";
    img.style.flexShrink = "1";

    img.onload = function () {
        img.style.width = "auto";
        img.style.height = "auto";
        img.style.maxWidth = "100%";
        img.style.maxHeight = "calc(100% - 42px)";
    };

    wrapper.appendChild(title);
    wrapper.appendChild(img);
    sheet.appendChild(wrapper);
}

// ============================================================
// CREATE PROFESSIONAL PHOTO
// ============================================================

async function createProfessionalPhoto() {
    if (!selectedFile) {
        setStatus("Please choose a photo first.", "error");
        return;
    }

    const formData = new FormData();

    formData.append("file", selectedFile);
    formData.append("background", selectedBackground);
    formData.append("photo_count", String(selectedCount));

    if (processBtn) {
        processBtn.disabled = true;
        processBtn.innerHTML = "<span>⏳</span> Processing...";
    }

    if (downloadBtn) {
        downloadBtn.disabled = true;
    }

    setStatus(
        "Creating professional passport photo and 4 × 6 sheet...",
        "processing"
    );

    try {
        const response = await fetch(`${API_URL}/create-photo`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Photo processing failed."
            );
        }

        resultData = data;

        const passportURL =
            `${API_URL}${data.passport_url}`;

        const sheetURL =
            `${API_URL}${data.sheet_url}`;

        // IMPORTANT:
        // Show the generated 4x6 SHEET, not the single passport photo.
        showGeneratedSheet(sheetURL);

        if (downloadBtn) {
            downloadBtn.disabled = false;
            downloadBtn.dataset.url = sheetURL;
        }

        setStatus(
            `Done! ${selectedCount} professional passport photos created.`,
            "success"
        );

        console.log("Passport result:", data);
        console.log("Passport URL:", passportURL);
        console.log("Sheet URL:", sheetURL);

    } catch (error) {
        console.error("Processing error:", error);

        setStatus(
            error.message || "Unable to process photo.",
            "error"
        );
    } finally {
        if (processBtn) {
            processBtn.disabled = false;
            processBtn.innerHTML =
                "<span>✦</span> Create Professional Photo";
        }
    }
}

// ============================================================
// PROCESS BUTTON
// ============================================================

if (processBtn) {
    processBtn.addEventListener(
        "click",
        createProfessionalPhoto
    );

    processBtn.disabled = true;
}

// ============================================================
// DOWNLOAD
// ============================================================

if (downloadBtn) {

    downloadBtn.addEventListener("click", async () => {

        const url = downloadBtn.dataset.url;

        if (!url) {
            setStatus("Create the photo first.", "error");
            return;
        }

        const originalText = downloadBtn.innerHTML;

        try {

            downloadBtn.disabled = true;
            downloadBtn.innerHTML = "<span>↓</span> Downloading...";

            const response = await fetch(url);

            if (!response.ok) {
                throw new Error("Unable to download the print sheet.");
            }

            const blob = await response.blob();
            const blobURL = URL.createObjectURL(blob);

            const link = document.createElement("a");
            link.href = blobURL;
            link.download = "AKSH-Passport-4x6-Sheet.jpg";

            document.body.appendChild(link);
            link.click();
            link.remove();

            URL.revokeObjectURL(blobURL);

            setStatus(
                "4 × 6 print sheet downloaded successfully.",
                "success"
            );

        } catch (error) {

            console.error("Download error:", error);

            setStatus(
                error.message || "Unable to download print sheet.",
                "error"
            );

        } finally {

            downloadBtn.disabled = false;
            downloadBtn.innerHTML = originalText;

        }

    });

    downloadBtn.disabled = true;
}

// ============================================================

// INITIAL STATE
// ============================================================

if (previewStatus) {
    previewStatus.textContent = "Waiting for photo";
}

console.log("AKSH Passport Photo Maker initialized.");
