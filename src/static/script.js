document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("agentForm");
    const pageMain = document.querySelector(".page-main");
    const outputSection = document.getElementById("outputSection");
    const loadingSection = document.getElementById("loadingSection");
    const errorSection = document.getElementById("errorSection");
    const outputContent = document.getElementById("outputContent");
    const resetBtn = document.getElementById("resetBtn");
    const errorCloseBtn = document.getElementById("errorCloseBtn");
    const clearBtn = document.getElementById("clearBtn");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const platform = document.getElementById("platform").value;
        const request = document.getElementById("request").value;
        const includeNews = document.getElementById("includeNews").checked;
        const objective = document.getElementById("objective").value;
        const tone = document.getElementById("tone").value;
        const audience = document.getElementById("audience").value;
        const product = document.getElementById("product").value;
        const cta = document.getElementById("cta").value;
        const length = document.getElementById("length").value;
        const compliance = document.getElementById("compliance").value;

        const enrichedRequest = `${request}\n\nParameters:\n- Objective: ${objective}\n- Tone: ${tone}\n- Audience: ${audience}\n- Product: ${product}\n- CTA: ${cta}\n- Length: ${length}\n- Compliance: ${compliance}`;

        // Hide form and show loading
        form.style.display = "none";
        outputSection.style.display = "none";
        errorSection.style.display = "none";
        loadingSection.style.display = "block";

        try {
            const response = await fetch("/api/generate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    platform,
                    request: enrichedRequest,
                    include_news: includeNews,
                }),
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || "Failed to generate content");
            }

            const data = await response.json();
            outputContent.textContent = data.content;

            // Show output section
            loadingSection.style.display = "none";
            outputSection.style.display = "block";
        } catch (error) {
            console.error("Error:", error);
            document.getElementById("errorMessage").textContent = error.message;

            // Show error section
            loadingSection.style.display = "none";
            errorSection.style.display = "block";
        }
    });

    resetBtn.addEventListener("click", () => {
        form.reset();
        form.style.display = "block";
        outputSection.style.display = "none";
        errorSection.style.display = "none";
        loadingSection.style.display = "none";
        document.getElementById("request").focus();
    });

    errorCloseBtn.addEventListener("click", () => {
        form.style.display = "block";
        errorSection.style.display = "none";
    });

    clearBtn.addEventListener("click", () => {
        form.reset();
        document.getElementById("request").focus();
    });

    // Focus on request field on load
    document.getElementById("request").focus();
});
