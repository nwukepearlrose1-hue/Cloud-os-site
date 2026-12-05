const button = document.getElementById("update");
const input = document.getElementById("done");
const result = document.getElementById("result");

const TOTAL_TASKS = 5;

function updateProgress() {
  const raw = input.value.trim();
  const done = Number(raw);

  // Only accept whole numbers from 0 to 5
  if (raw === "" || !Number.isInteger(done) || done < 0 || done > TOTAL_TASKS) {
    input.setAttribute("aria-invalid", "true");
    result.textContent = "Please enter a whole number from 0 to " + TOTAL_TASKS + ".";
    result.style.color = "#b00020";
    input.focus();
    return;
  }

  input.removeAttribute("aria-invalid");
  const percent = Math.round((done / TOTAL_TASKS) * 100);
  result.textContent = "You have finished " + done + " of " + TOTAL_TASKS +
    " tasks (" + percent + "% of the assignment).";
  result.style.color = "";
}

button.addEventListener("click", updateProgress);

// Pressing Enter in the box works the same as clicking Update
input.addEventListener("keydown", function (event) {
  if (event.key === "Enter") {
    updateProgress();
  }
});
