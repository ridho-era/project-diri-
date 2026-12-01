"use strict";

document.addEventListener("DOMContentLoaded", function () {

    /* =================================================
       BAGIAN 1: LANGKAH JEDA
       ================================================= */

    const steps = Array.from(
        document.querySelectorAll("[data-pause-step]")
    );

    const previousButton = document.getElementById(
        "pause-previous"
    );

    const nextButton = document.getElementById(
        "pause-next"
    );

    const skipButton = document.getElementById(
        "pause-skip"
    );

    const stepLabel = document.getElementById(
        "pause-step-label"
    );

    const stepCount = document.getElementById(
        "pause-step-count"
    );

    const progressBar = document.getElementById(
        "pause-progress-bar"
    );

    const progressTrack = document.getElementById(
        "pause-progress"
    );

    const liveMessage = document.getElementById(
        "pause-live-message"
    );

    let currentStep = 0;


    function showStep(index) {

        if (!steps.length) {
            return;
        }

        if (index < 0 || index >= steps.length) {
            return;
        }

        currentStep = index;

        steps.forEach(function (step, i) {

            step.hidden = i !== currentStep;

        });


        const total = steps.length;

        const current = currentStep + 1;

        stepLabel.textContent =
            "Langkah " + current;

        stepCount.textContent =
            current + " dari " + total;


        const percentage =
            (current / total) * 100;

        progressBar.style.width =
            percentage + "%";

        progressTrack.setAttribute(
            "aria-valuemax",
            String(total)
        );

        progressTrack.setAttribute(
            "aria-valuenow",
            String(current)
        );


        previousButton.disabled =
            currentStep === 0;

        nextButton.textContent =
            currentStep === total - 1
                ? "Selesai"
                : "Berikutnya";

        skipButton.disabled = false;


        if (currentStep === total - 1) {

            skipButton.textContent = "Lewati langkah ini";

        } else {

            skipButton.textContent = "Lewati";

        }


        liveMessage.textContent =
            "Menampilkan " +
            steps[currentStep].querySelector("h2").textContent;

    }


    if (steps.length && previousButton && nextButton) {

        previousButton.addEventListener(
            "click",
            function () {

                showStep(currentStep - 1);

            }
        );


        nextButton.addEventListener(
            "click",
            function () {

                if (currentStep < steps.length - 1) {

                    showStep(currentStep + 1);

                } else {

                    liveMessage.textContent =
                        "Kamu telah sampai pada langkah terakhir. " +
                        "Terima kasih sudah mengikuti aktivitas ini.";

                    nextButton.disabled = true;

                    skipButton.disabled = true;

                }

            }
        );


        skipButton.addEventListener(
            "click",
            function () {

                if (currentStep < steps.length - 1) {

                    showStep(currentStep + 1);

                } else {

                    liveMessage.textContent =
                        "Aktivitas jeda selesai. " +
                        "Kamu boleh melanjutkan aktivitasmu.";

                    nextButton.disabled = true;

                    skipButton.disabled = true;

                }

            }
        );


        showStep(0);

    } else if (!steps.length) {

        if (previousButton) {
            previousButton.disabled = true;
        }

        if (nextButton) {
            nextButton.disabled = true;
        }

        if (skipButton) {
            skipButton.disabled = true;
        }

        if (liveMessage) {
            liveMessage.textContent =
                "Belum ada langkah jeda yang tersedia.";
        }

    }


    /* =================================================
       BAGIAN 2: PEMANDU NAPAS
       ================================================= */

    const circle = document.getElementById(
        "breathing-circle"
    );

    const breathingInstruction = document.getElementById(
        "breathing-instruction"
    );

    const breathingCount = document.getElementById(
        "breathing-count"
    );

    const startButton = document.getElementById(
        "breathing-start"
    );

    const stopButton = document.getElementById(
        "breathing-stop"
    );


    if (
        !circle ||
        !breathingInstruction ||
        !breathingCount ||
        !startButton ||
        !stopButton
    ) {
        return;
    }


    const reducedMotion = window.matchMedia(
        "(prefers-reduced-motion: reduce)"
    );


    let breathingTimer = null;

    let phaseIndex = 0;

    let cycleCount = 0;


    const phases = [
        {
            label: "Tarik napas perlahan, sesuai kenyamananmu.",
            className: "phase-inhale"
        },
        {
            label: "Hembuskan napas secara perlahan.",
            className: "phase-exhale"
        }
    ];


    function stopBreathing() {

        if (breathingTimer !== null) {

            window.clearInterval(breathingTimer);

            breathingTimer = null;

        }

        circle.classList.remove("is-breathing");

        circle.classList.remove("phase-inhale");

        circle.classList.remove("phase-exhale");

        startButton.disabled = false;

        stopButton.disabled = true;

        breathingInstruction.textContent =
            "Pemandu napas dihentikan. " +
            "Kamu boleh kembali bernapas seperti biasa.";

    }


    function updateBreathingPhase() {

        const phase = phases[phaseIndex];

        circle.classList.remove("phase-inhale");

        circle.classList.remove("phase-exhale");

        circle.classList.add(phase.className);

        breathingInstruction.textContent = phase.label;

        if (phaseIndex === 0 && cycleCount > 0) {

            cycleCount += 1;

        }

        breathingCount.textContent =
            "Siklus: " + cycleCount;

        phaseIndex = (phaseIndex + 1) % phases.length;

    }


    function startBreathing() {

        if (reducedMotion.matches) {

            breathingInstruction.textContent =
                "Preferensi gerak dikurangi aktif. " +
                "Animasi otomatis tidak dijalankan. " +
                "Kamu tetap dapat memperhatikan napas " +
                "dengan nyaman tanpa panduan visual.";

            return;

        }

        if (breathingTimer !== null) {
            return;
        }

        phaseIndex = 0;

        cycleCount = 0;

        circle.classList.add("is-breathing");

        startButton.disabled = true;

        stopButton.disabled = false;

        updateBreathingPhase();


        breathingTimer = window.setInterval(
            updateBreathingPhase,
            4000
        );

    }


    startButton.addEventListener(
        "click",
        startBreathing
    );


    stopButton.addEventListener(
        "click",
        stopBreathing
    );


    reducedMotion.addEventListener(
        "change",
        function (event) {

            if (event.matches) {

                stopBreathing();

                breathingInstruction.textContent =
                    "Preferensi gerak dikurangi aktif. " +
                    "Gunakan panduan tanpa animasi.";

            }

        }
    );


    if (reducedMotion.matches) {

        breathingInstruction.textContent =
            "Animasi tidak digunakan karena preferensi " +
            "gerak pada perangkatmu dikurangi. " +
            "Kamu tetap dapat mengikuti napas secara alami.";

    }

});