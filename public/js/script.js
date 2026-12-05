
document.addEventListener("DOMContentLoaded", function () {
    const resumeFile = document.getElementById("resumeFile");
    const fileName = document.getElementById("fileName");

    if (!resumeFile || !fileName) {
        console.error("Resume upload elements not found.");
        return;
    }

    resumeFile.addEventListener("change", function () {
        const file = resumeFile.files[0];

        if (file) {
            fileName.textContent = "Selected file: " + file.name;
            console.log("Selected file:", file.name);
        } else {
            fileName.textContent = "No file selected";
        }
    });
});
