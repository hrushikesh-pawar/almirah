// Almirah — small progressive enhancements. Every page works without this file.
"use strict";

// Show a preview of the chosen photo before upload.
document.addEventListener("change", (event) => {
  const input = event.target;
  if (!(input instanceof HTMLInputElement) || input.type !== "file") return;
  const preview = input.form?.querySelector("[data-photo-preview]");
  const file = input.files?.[0];
  if (!preview || !file) return;
  preview.src = URL.createObjectURL(file);
  preview.alt = "Preview of the new photo";
  preview.hidden = false;
});
