"use strict";

document.addEventListener("DOMContentLoaded", function () {

    const situationContainer = document.getElementById(
        "situation-choice"
    );

    if (!situationContainer) {
        return;
    }

    const choices = Array.from(
        situationContainer.querySelectorAll(
            "[data-emotion-choice]"
        )
    );

    const feedback = document.getElementById(
        "educational-feedback"
    );

    const status = document.getElementById(
        "situation-status"
    );

    if (!choices.length) {
        return;
    }


    function updateChoices() {

        const selected = choices.filter(
            function (choice) {
                return choice.checked;
            }
        );

        const total = selected.length;

        if (total > 0) {

            feedback.hidden = false;

            status.textContent =
                "Kamu memilih " +
                total +
                " kemungkinan perasaan. " +
                "Tidak ada jawaban tunggal yang benar.";

        } else {

            feedback.hidden = true;

            status.textContent =
                "Kamu belum memilih emosi. " +
                "Tidak masalah jika ingin melewati aktivitas ini.";

        }

    }


    choices.forEach(function (choice) {

        choice.addEventListener(
            "change",
            updateChoices
        );

    });


    updateChoices();

});