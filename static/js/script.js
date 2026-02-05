const input = document.getElementById("examInput");
const button = document.getElementById("pdfBtn");

button.addEventListener("click", () => {
    if (input.value.trim() !== "") {
        window.location.href = "/pdf/" + input.value;
    } else {
        alert("Please enter an exam code.");
    }
});
input.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
        button.click();
    }
});
