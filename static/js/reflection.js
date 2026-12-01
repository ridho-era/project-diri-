"use strict";

document.addEventListener("DOMContentLoaded", function () {

    /* =================================================
       BAGIAN 1: AMBIL ELEMEN
       ================================================= */

    const steps = Array.from(
        document.querySelectorAll("[data-reflection-step]")
    );

    const previousButton = document.getElementById(
        "reflection-previous"
    );

    const nextButton = document.getElementById(
        "reflection-next"
    );

    const skipButton = document.getElementById(
        "reflection-skip"
    );

    const clearButton = document.getElementById(
        "reflection-clear"
    );

    const printButton = document.getElementById(
        "reflection-print"
    );

    const downloadButton = document.getElementById(
        "reflection-download"
    );

    const status = document.getElementById(
        "reflection-status"
    );

    const exportStatus = document.getElementById(
        "reflection-export-status"
    );

    const stepLabel = document.getElementById(
        "reflection-step-label"
    );

    const stepCount = document.getElementById(
        "reflection-step-count"
    );

    const progressBar = document.getElementById(
        "reflection-progress-bar"
    );

    const progressTrack = document.getElementById(
        "reflection-progress"
    );

    const printSummary = document.getElementById(
        "reflection-print-summary"
    );

    const summaryContent = document.getElementById(
        "reflection-summary-content"
    );


    if (
        !steps.length ||
        !previousButton ||
        !nextButton ||
        !skipButton
    ) {
        return;
    }


    /* =================================================
       BAGIAN 2: DATA SEMENTARA BROWSER
       ================================================= */

    const answers = {
        situation: {},
        emotion: {},
        need: {},
        response: {}
    };


    const skippedSteps = new Set();


    let currentStep = 0;

    let finished = false;


    /*
     * Data hanya hidup selama halaman ini terbuka.
     * Tidak ada penyimpanan permanen.
     */


    /* =================================================
       BAGIAN 3: FUNGSI BANTU
       ================================================= */

    function currentStepElement() {

        return steps[currentStep];

    }


    function fieldKey(field) {

        if (field.dataset.answerField === "strength") {

            return "strength";

        }

        return "question_" + field.dataset.questionId;

    }


    function captureStep(index) {

        const step = steps[index];

        if (!step) {
            return;
        }

        const stageKey = step.dataset.stepKey;

        const fields = step.querySelectorAll(
            "[data-answer-field]"
        );


        fields.forEach(function (field) {

            const key = fieldKey(field);

            const value = field.value.trim();

            if (value.length > 0) {

                answers[stageKey][key] = value;

            } else {

                delete answers[stageKey][key];

            }

        });

    }


    function captureAllSteps() {

        steps.forEach(function (_, index) {

            captureStep(index);

        });

    }


    function updateProgress() {

        const total = steps.length;

        const current = currentStep + 1;

        const percentage =
            (current / total) * 100;

        stepCount.textContent =
            current + " dari " + total;

        stepLabel.textContent =
            "Langkah " +
            current +
            ": " +
            steps[currentStep].dataset.stepLabel;


        progressBar.style.width =
            percentage + "%";

        progressTrack.setAttribute(
            "aria-valuenow",
            String(current)
        );

    }


    function focusCurrentHeading() {

        const heading = currentStepElement().querySelector(
            "h2"
        );

        if (heading) {

            heading.setAttribute("tabindex", "-1");

            heading.focus();

        }

    }


    /* =================================================
       BAGIAN 4: NAVIGASI LANGKAH
       ================================================= */

    function showStep(index) {

        if (index < 0 || index >= steps.length) {
            return;
        }

        currentStep = index;

        finished = false;


        steps.forEach(function (step, i) {

            step.hidden = i !== currentStep;

        });


        previousButton.disabled =
            currentStep === 0;

        nextButton.disabled = false;

        skipButton.disabled = false;

        nextButton.textContent =
            currentStep === steps.length - 1
                ? "Lihat ringkasan"
                : "Berikutnya";


        skipButton.textContent = "Lewati";

        updateProgress();

        status.textContent =
            "Langkah " +
            (currentStep + 1) +
            " dari " +
            steps.length;


        printSummary.hidden = true;

    }


    function goNext() {

        captureStep(currentStep);

        skippedSteps.delete(
            steps[currentStep].dataset.stepKey
        );

        if (currentStep < steps.length - 1) {

            showStep(currentStep + 1);

        } else {

            showSummary();

        }

    }


    function goPrevious() {

        captureStep(currentStep);

        if (currentStep > 0) {

            showStep(currentStep - 1);

        }

    }


    function skipCurrentStep() {

        const step = currentStepElement();

        const stageKey = step.dataset.stepKey;


        /*
         * Menghapus isi langkah yang sedang dilewati
         * dari memori JavaScript.
         */

        step.querySelectorAll(
            "[data-answer-field]"
        ).forEach(function (field) {

            field.value = "";

        });


        answers[stageKey] = {};

        skippedSteps.add(stageKey);


        if (currentStep < steps.length - 1) {

            showStep(currentStep + 1);

        } else {

            showSummary();

        }

        status.textContent =
            "Langkah dilewati. Kamu boleh melanjutkan.";

    }


    previousButton.addEventListener(
        "click",
        goPrevious
    );


    nextButton.addEventListener(
        "click",
        goNext
    );


    skipButton.addEventListener(
        "click",
        skipCurrentStep
    );


    /* =================================================
       BAGIAN 5: MEMBUAT RINGKASAN
       ================================================= */

    function buildSummary() {

        captureAllSteps();

        summaryContent.replaceChildren();


        steps.forEach(function (step) {

            const stageKey = step.dataset.stepKey;

            const stageLabel = step.dataset.stepLabel;

            const heading = document.createElement("h2");

            heading.textContent = stageLabel;

            summaryContent.appendChild(heading);


            const entries = answers[stageKey];

            const keys = Object.keys(entries);


            if (keys.length === 0) {

                const empty = document.createElement("p");

                empty.textContent =
                    "Tidak ada jawaban yang diisi pada langkah ini.";

                summaryContent.appendChild(empty);

                return;

            }


            const list = document.createElement("ul");


            keys.forEach(function (key) {

                const field = step.querySelector(
                    '[data-question-id="' +
                    key.replace("question_", "") +
                    '"], [data-answer-field="strength"]'
                );


                let label = "Catatan";

                if (key === "strength") {

                    label = "Hal atau kekuatan yang dapat membantu";

                } else if (field) {

                    label =
                        field.dataset.questionLabel ||
                        "Catatan";

                }


                const item = document.createElement("li");

                const title = document.createElement("strong");

                const text = document.createElement("p");


                title.textContent = label;

                text.textContent = entries[key];


                item.appendChild(title);

                item.appendChild(text);

                list.appendChild(item);

            });


            summaryContent.appendChild(list);

        });

    }


    function showSummary() {

        buildSummary();

        finished = true;


        steps.forEach(function (step) {

            step.hidden = true;

        });


        printSummary.hidden = false;

        previousButton.disabled = true;

        nextButton.disabled = true;

        skipButton.disabled = true;


        stepLabel.textContent =
            "Selesai";

        stepCount.textContent =
            "4 dari 4";


        progressBar.style.width = "100%";

        progressTrack.setAttribute(
            "aria-valuenow",
            "4"
        );


        status.textContent =
            "Ringkasan dibuat sementara di halaman ini.";


        printSummary.scrollIntoView({
            behavior: window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches ? "auto" : "smooth",
            block: "start"
        });

    }


    /* =================================================
       BAGIAN 6: HAPUS JAWABAN
       ================================================= */

    function clearAllAnswers() {

        const confirmed = window.confirm(
            "Hapus semua jawaban refleksi pada halaman ini?"
        );

        if (!confirmed) {
            return;
        }


        Object.keys(answers).forEach(function (key) {

            answers[key] = {};

        });


        skippedSteps.clear();


        document.querySelectorAll(
            "[data-answer-field]"
        ).forEach(function (field) {

            field.value = "";

        });


        printSummary.hidden = true;

        summaryContent.replaceChildren();


        finished = false;

        currentStep = 0;


        showStep(0);


        status.textContent =
            "Semua jawaban pada halaman ini telah dihapus.";

        exportStatus.textContent =
            "Jawaban telah dihapus dari memori halaman.";

    }


    clearButton.addEventListener(
        "click",
        clearAllAnswers
    );


    /* =================================================
       BAGIAN 7: CETAK / SIMPAN PDF
       ================================================= */

    function printAnswers() {

        captureAllSteps();

        buildSummary();

        printSummary.hidden = false;


        document.body.classList.add(
            "print-mode"
        );


        window.print();

    }


    printButton.addEventListener(
        "click",
        printAnswers
    );


    /* =================================================
       BAGIAN 8: UNDUH TXT
       ================================================= */

    function createTextFile() {

        captureAllSteps();


        const lines = [];

        lines.push("CATATAN REFLEKSI DIRI+");

        lines.push("");

        lines.push(
            "Catatan ini dibuat secara lokal melalui browser."
        );

        lines.push(
            "Dokumen ini bukan hasil diagnosis atau penilaian."
        );

        lines.push("");


        steps.forEach(function (step) {

            const stageKey = step.dataset.stepKey;

            const stageLabel = step.dataset.stepLabel;

            lines.push(
                "================================"
            );

            lines.push(stageLabel);

            lines.push(
                "================================"
            );

            const entries = answers[stageKey];

            const keys = Object.keys(entries);


            if (keys.length === 0) {

                lines.push(
                    "Tidak ada jawaban yang diisi."
                );

                lines.push("");

                return;

            }


            keys.forEach(function (key) {

                let label = "Catatan";

                if (key === "strength") {

                    label =
                        "Hal atau kekuatan yang dapat membantu";

                } else {

                    const questionId =
                        key.replace("question_", "");

                    const field = step.querySelector(
                        '[data-question-id="' +
                        questionId +
                        '"]'
                    );

                    if (field) {

                        label =
                            field.dataset.questionLabel ||
                            "Catatan";

                    }

                }


                lines.push(label + ":");

                lines.push(entries[key]);

                lines.push("");

            });

        });


        return lines.join("\n");

    }


    function downloadTextFile() {

        const content = createTextFile();


        const blob = new Blob(
            [content],
            {
                type: "text/plain;charset=utf-8"
            }
        );


        const objectUrl = URL.createObjectURL(blob);

        const link = document.createElement("a");


        link.href = objectUrl;

        link.download = "catatan-refleksi-diri-plus.txt";


        document.body.appendChild(link);

        link.click();

        link.remove();


        URL.revokeObjectURL(objectUrl);


        exportStatus.textContent =
            "Berkas teks dibuat melalui browser. " +
            "Periksa folder Unduhan pada perangkatmu.";

    }


    downloadButton.addEventListener(
        "click",
        downloadTextFile
    );


    /* =================================================
       BAGIAN 9: MENGATUR MODE CETAK
       ================================================= */

    window.addEventListener(
        "afterprint",
        function () {

            document.body.classList.remove(
                "print-mode"
            );

        }
    );



    /* =================================================
       MODE JURNAL: kirim hanya setelah tombol simpan ditekan
       ================================================= */
    const saveJournalButton = document.getElementById("reflection-save-journal");
    const journalForm = document.getElementById("journal-save-form");

    if (saveJournalButton && journalForm) {
        saveJournalButton.addEventListener("click", function () {
            captureAllSteps();
            const situationText = Object.values(answers.situation).join("\n");
            const needText = Object.values(answers.need).join("\n");
            document.getElementById("journal-situation").value = situationText;
            document.getElementById("journal-need").value = needText;
            document.getElementById("journal-note").value = JSON.stringify(answers, null, 2);
            const ok = window.confirm("Simpan jawaban ini ke jurnal pribadimu? Guru BK hanya dapat membacanya bila kamu membagikan entri ini.");
            if (ok) {
                saveJournalButton.disabled = true;
                saveJournalButton.textContent = "Menyimpan…";
                journalForm.submit();
            }
        });
    }

    /* =================================================
       BAGIAN 10: MULAI
       ================================================= */

    showStep(0);

});