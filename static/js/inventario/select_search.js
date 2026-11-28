
(() => {
    function initializeSearchSelects(root = document) {
        if (typeof TomSelect === "undefined") {
            console.error("Tom Select no está disponible.");
            return;
        }

        root.querySelectorAll("select[data-search-select]").forEach((select) => {
            // Evita inicializar dos veces el mismo selector.
            if (select.tomselect) {
                return;
            }

            new TomSelect(select, {
                create: false,
                allowEmptyOption: true,
                maxOptions: 1000,
                placeholder: "Escribe para buscar...",
                searchField: ["text"],
            });
        });
    }

    initializeSearchSelects();
})();
