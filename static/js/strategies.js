"use strict";

document.addEventListener("DOMContentLoaded", function () {

    /* =================================================
       BAGIAN 1: MEMBACA DATA STRATEGI
       ================================================= */

    const dataElement = document.getElementById(
        "strategy-data"
    );

    const strategyOptions = document.querySelectorAll(
        "[data-strategy-choice]"
    );

    const stepSection = document.getElementById(
        "strategy-step-section"
    );

    const stepChoices = document.getElementById(
        "strategy-step-choices"
    );

    const selectedDescription = document.getElementById(
        "strategy-selected-description"
    );

    const stepStatus = document.getElementById(
        "strategy-step-status"
    );

    const summary = document.getElementById(
        "strategy-summary"
    );

    const printButton = document.getElementById(
        "strategy-print"
    );

    const printArea = document.getElementById(
        "strategy-print-area"
    );


    if (!dataElement) {
        return;
    }


    let strategies = [];

    try {

        strategies = JSON.parse(
            dataElement.textContent
        );

    } catch (error) {

        console.error(
            "Data strategi tidak dapat dibaca."
        );

        return;

    }


    /* =================================================
       BAGIAN 2: DATA PILIHAN SEMENTARA
       ================================================= */

    let selectedStrategy = null;

    let selectedStep = null;


    /* =================================================
       BAGIAN 3: MENAMPILKAN PILIHAN LANGKAH
       ================================================= */

    function displaySteps(strategy) {

        selectedStep = null;

        stepChoices.replaceChildren();

        summary.hidden = true;

        stepSection.hidden = false;


        selectedDescription.textContent =
            strategy.summary;


        if (
            !Array.isArray(strategy.steps) ||
            strategy.steps.length === 0
        ) {

            stepStatus.textContent =
                "Belum ada langkah yang tersedia " +
                "untuk strategi ini.";

            return;

        }


        stepStatus.textContent =
            "Pilih satu langkah yang ingin kamu coba.";


        strategy.steps.forEach(
            function (step, index) {

                const wrapper =
                    document.createElement("label");

                wrapper.className =
                    "strategy-step-option";


                const radio =
                    document.createElement("input");

                radio.type = "radio";

                radio.name = "temporary-strategy-step";

                radio.value = String(index);

                radio.dataset.stepIndex = String(index);


                const text =
                    document.createElement("span");

                text.textContent = step;


                wrapper.appendChild(radio);

                wrapper.appendChild(text);

                stepChoices.appendChild(wrapper);


                radio.addEventListener(
                    "change",
                    function () {

                        if (radio.checked) {

                            selectedStep = step;

                            stepStatus.textContent =
                                "Langkah pilihanmu telah dipilih.";

                            displaySummary();

                        }

                    }
                );

            }
        );

    }


    /* =================================================
       BAGIAN 4: MEMILIH STRATEGI
       ================================================= */

    strategyOptions.forEach(
        function (radio) {

            radio.addEventListener(
                "change",
                function () {

                    if (!radio.checked) {
                        return;
                    }


                    const selectedId =
                        Number(radio.value);


                    selectedStrategy =
                        strategies.find(
                            function (strategy) {

                                return strategy.id === selectedId;

                            }
                        );


                    selectedStep = null;

                    summary.hidden = true;

                    printArea.hidden = true;


                    if (selectedStrategy) {

                        displaySteps(
                            selectedStrategy
                        );

                    }

                }
            );

        }
    );


    /* =================================================
       BAGIAN 5: MEMBUAT KARTU RINGKASAN
       ================================================= */

    function displaySummary() {

        if (
            !selectedStrategy ||
            !selectedStep
        ) {
            return;
        }


        document.getElementById(
            "summary-strategy-name"
        ).textContent = selectedStrategy.name;


        document.getElementById(
            "summary-strategy-description"
        ).textContent = selectedStrategy.summary;


        document.getElementById(
            "summary-step-text"
        ).textContent = selectedStep;


        summary.hidden = false;

        summary.scrollIntoView({
            behavior: window.matchMedia(
                "(prefers-reduced-motion: reduce)"
            ).matches ? "auto" : "smooth",
            block: "nearest"
        });

    }


    /* =================================================
       BAGIAN 6: CETAK KARTU
       ================================================= */

    function printStrategy() {

        if (
            !selectedStrategy ||
            !selectedStep
        ) {
            return;
        }


        document.getElementById(
            "print-strategy-name"
        ).textContent = selectedStrategy.name;


        document.getElementById(
            "print-strategy-description"
        ).textContent = selectedStrategy.summary;


        document.getElementById(
            "print-step-text"
        ).textContent = selectedStep;


        printArea.hidden = false;


        document.body.classList.add(
            "print-mode"
        );


        window.print();

    }


    if (printButton) {

        printButton.addEventListener(
            "click",
            printStrategy
        );

    }


    /* =================================================
       BAGIAN 7: SELESAI CETAK
       ================================================= */

    window.addEventListener(
        "afterprint",
        function () {

            document.body.classList.remove(
                "print-mode"
            );

        }
    );

});