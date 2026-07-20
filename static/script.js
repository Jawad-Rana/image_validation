let allImages = [];
let currentIndex = 0;

const categoryFilter = document.getElementById("categoryFilter");
const brandFilter = document.getElementById("brandFilter");
const statusFilter = document.getElementById("statusFilter");
const countsBox = document.getElementById("countsBox");

const mainImage = document.getElementById("mainImage");
const imgLoading = document.getElementById("imgLoading");
const brandTag = document.getElementById("brandTag");
const categoryTag = document.getElementById("categoryTag");
const positionTag = document.getElementById("positionTag");
const currentStatus = document.getElementById("currentStatus");
const idTag = document.getElementById("idTag");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const trueBtn = document.getElementById("trueBtn");
const falseBtn = document.getElementById("falseBtn");
const startFromInput = document.getElementById("startFromInput");
async function loadFilters() {
  const res = await fetch("/api/filters");
  const data = await res.json();

  data.categories.forEach(c => {
    const opt = document.createElement("option");
    opt.value = c; opt.textContent = c;
    categoryFilter.appendChild(opt);
  });

  data.brands.forEach(b => {
    const opt = document.createElement("option");
    opt.value = b; opt.textContent = b;
    brandFilter.appendChild(opt);
  });
}

async function loadImages() {
  const params = new URLSearchParams({
    category: categoryFilter.value,
    brand: brandFilter.value,
    status: statusFilter.value
  });

  const res = await fetch("/api/images?" + params.toString());
  const data = await res.json();
  allImages = data.images;
  const startFrom = parseInt(startFromInput.value) || 1;
  currentIndex = Math.min(Math.max(startFrom - 1, 0), Math.max(allImages.length - 1, 0));

  countsBox.textContent = `${data.total} image(s) found`;
  renderCurrent();
}

function renderCurrent() {
  if (allImages.length === 0) {
    mainImage.src = "";
    brandTag.textContent = "Brand: -";
    categoryTag.textContent = "Category: -";
    positionTag.textContent = "0 / 0";
    idTag.textContent = "ID: -"; 
    currentStatus.textContent = "No images match this filter";
    trueBtn.classList.remove("active-true");
    falseBtn.classList.remove("active-false");
    prevBtn.disabled = true;
    nextBtn.disabled = true;
    return;
  }

  const item = allImages[currentIndex];

  if (item.icon_url) {
    imgLoading.textContent = "Loading image...";
    imgLoading.style.display = "block";
    mainImage.style.opacity = 0;
    mainImage.src = item.icon_url;
  } else {
    mainImage.src = "";
    mainImage.style.opacity = 0;
    imgLoading.textContent = "No icon available";
    imgLoading.style.display = "block";
  }

  brandTag.textContent = "Brand: " + item.brand;
  categoryTag.textContent = "Category: " + item.category;
  positionTag.textContent = `${currentIndex + 1} / ${allImages.length}`;
 idTag.textContent = "ID: " + item.csv_id;

  trueBtn.classList.toggle("active-true", item.validation === "true");
  falseBtn.classList.toggle("active-false", item.validation === "false");

  if (item.validation === "true") currentStatus.textContent = "Marked: True";
  else if (item.validation === "false") currentStatus.textContent = "Marked: False";
  else currentStatus.textContent = "Not reviewed yet";

  prevBtn.disabled = currentIndex === 0;
  nextBtn.disabled = currentIndex === allImages.length - 1;
}

mainImage.addEventListener("load", () => {
  imgLoading.style.display = "none";
  mainImage.style.opacity = 1;
});
mainImage.addEventListener("error", () => {
  imgLoading.textContent = "Image load failed";
});

async function setValidation(value) {
  if (allImages.length === 0) return;
  const item = allImages[currentIndex];

  const res = await fetch("/api/validate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id: item.id, value })
  });
  const data = await res.json();

  if (data.success) {
    allImages[currentIndex].validation = value;
    renderCurrent();
  }
}

prevBtn.addEventListener("click", () => {
  if (currentIndex > 0) { currentIndex--; renderCurrent(); }
});
nextBtn.addEventListener("click", () => {
  if (currentIndex < allImages.length - 1) { currentIndex++; renderCurrent(); }
});
trueBtn.addEventListener("click", () => setValidation("true"));
falseBtn.addEventListener("click", () => setValidation("false"));

document.addEventListener("keydown", (e) => {
  if (e.key === "ArrowLeft") prevBtn.click();
  if (e.key === "ArrowRight") nextBtn.click();
  if (e.key.toLowerCase() === "t") trueBtn.click();
  if (e.key.toLowerCase() === "f") falseBtn.click();
});

[categoryFilter, brandFilter, statusFilter].forEach(el =>
  el.addEventListener("change", loadImages)
);
startFromInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") loadImages();
});
loadFilters().then(loadImages);
