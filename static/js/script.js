
const resumeFile = document.getElementById("resumeFile");
const fileName = document.getElementById("fileName");

if (resumeFile && fileName) {
    resumeFile.addEventListener("change", function () {
        const file = this.files[0];

        if (file) {
            fileName.textContent = "Selected file: " + file.name;
        } else {
            fileName.textContent = "";
        }
    });
}
