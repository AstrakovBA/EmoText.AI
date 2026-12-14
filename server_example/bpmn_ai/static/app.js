const importBpmnButton = document.getElementById("importBpmnButton");
const bpmnFileInput = document.getElementById("bpmnFileInput");
const clearHistoryButton =
    document.getElementById("clearHistoryButton");

const newModelButton =
    document.getElementById("newModelButton");

const descriptionInput =
    document.getElementById("description");

const generateButton =
    document.getElementById("generateButton");

const exampleButton =
    document.getElementById("exampleButton");

const statusElement =
    document.getElementById("status");

const checkButton =
    document.getElementById("checkBpmn");

const fixButton =
    document.getElementById("fixBpmn");

const checkResultContainer =
    document.getElementById("check-result");

let lastCheckResult = null;

let historyItems =
    JSON.parse(
        localStorage.getItem("bpmnHistory") || "[]"
    );
// =========================================================
// BPMN MODELER
// =========================================================

const modeler = new BpmnJS({
    container: "#canvas"
});


// =========================================================
// STATUS
// =========================================================

function setStatus(message, type = "") {
    statusElement.textContent = message;
    statusElement.className = "status";

    if (type) {
        statusElement.classList.add(type);
    }
}


// =========================================================
// LOADING
// =========================================================

function setLoading(isLoading, message = "") {
    generateButton.disabled = isLoading;
    exampleButton.disabled = isLoading;
    newModelButton.disabled = isLoading;

    setEditorLoading(isLoading);

    if (isLoading) {
        generateButton.classList.add("is-loading");
        generateButton.textContent = "Генерация BPMN...";

        statusElement.classList.add("loading-status");
        statusElement.textContent =
            message || "Анализ описания через GigaChat...";
    } else {
        generateButton.classList.remove("is-loading");
        generateButton.textContent =
            "Сгенерировать BPMN";

        statusElement.classList.remove(
            "loading-status"
        );
    }
}
// =========================================================
// NEW MODEL
// =========================================================

async function createNewModel() {
    try {
        newModelButton.disabled = true;

        setStatus(
            "Создаём новую BPMN-модель..."
        );

        // Очищаем текущую диаграмму
        await modeler.clear();

        // Загружаем пустую BPMN-модель
        await modeler.importXML(emptyBpmn);

        // Подгоняем масштаб
        getCanvas().zoom("fit-viewport");

        // Очищаем описание
        descriptionInput.value = "";

        // Сбрасываем результат проверки
        lastCheckResult = null;

        // Блокируем автоисправление
        if (fixButton) {
            fixButton.disabled = true;
        }

        // Убираем результат проверки
        checkResultContainer.classList.add("hidden");
        checkResultContainer.innerHTML = "";

        // Сбрасываем статус
        setStatus(
            "Новая модель готова.",
            "success"
        );

        // Фокусируем textarea
        descriptionInput.focus();

    } catch (error) {
        console.error(error);

        setStatus(
            "Не удалось создать новую модель: " +
            error.message,
            "error"
        );

    } finally {
        newModelButton.disabled = false;
    }
}

newModelButton.addEventListener(
    "click",
    createNewModel
);
// =========================================================
// EXAMPLE
// =========================================================

exampleButton.addEventListener("click", () => {
    descriptionInput.value = `
Клиент оформляет заказ
в интернет-магазине.

Система проверяет наличие товара.

Если товар есть,
клиент оплачивает заказ.

Если оплата успешна,
система подтверждает заказ.

Если товара нет,
клиент получает сообщение
об отсутствии товара.

Если оплата не прошла,
клиент получает сообщение
об ошибке оплаты.
`.trim();

    setStatus("Пример загружен.");
});

// =========================================================
// HISTORY
// =========================================================

function saveHistory() {
    localStorage.setItem(
        "bpmnHistory",
        JSON.stringify(historyItems)
    );
}


function renderHistory() {
    const historyList =
        document.getElementById("historyList");

    const historyCount =
        document.getElementById("historyCount");

    if (!historyList) {
        return;
    }

    historyCount.textContent =
        historyItems.length;

    if (historyItems.length === 0) {
        historyList.innerHTML = `
            <div class="history-empty">
                Здесь появятся ваши модели
            </div>
        `;

        return;
    }

    historyList.innerHTML = "";

    historyItems.forEach((item) => {
        const element =
            document.createElement("div");

        element.className =
            "history-item";

        element.innerHTML = `
            <button
                class="history-item-remove"
                title="Удалить"
            >
                ×
            </button>

            <div class="history-item-title">
                ${escapeHtml(item.name)}
            </div>

            <div class="history-item-time">
                ${escapeHtml(item.time)}
            </div>
        `;

        element.addEventListener(
            "click",
            () => loadHistoryItem(item)
        );

        const removeButton =
            element.querySelector(
                ".history-item-remove"
            );

        removeButton.addEventListener(
            "click",
            (event) => {
                event.stopPropagation();

                removeHistoryItem(item.id);
            }
        );

        historyList.appendChild(element);
    });
}


async function loadHistoryItem(item) {
    try {
        setStatus(
            "Загружаем модель из истории..."
        );

        await modeler.clear();

        await modeler.importXML(
            item.xml
        );

        getCanvas().zoom(
            "fit-viewport"
        );

        descriptionInput.value =
            item.description || "";

        lastCheckResult = null;

        if (fixButton) {
            fixButton.disabled = true;
        }

        checkResultContainer.classList.add(
            "hidden"
        );

        setStatus(
            "Модель загружена из истории.",
            "success"
        );

    } catch (error) {
        console.error(error);

        setStatus(
            "Не удалось загрузить модель: " +
            error.message,
            "error"
        );
    }
}


function removeHistoryItem(id) {
    historyItems =
        historyItems.filter(
            item => item.id !== id
        );

    saveHistory();
    renderHistory();

    setStatus(
        "Модель удалена из истории."
    );
}
function clearHistory() {
    if (historyItems.length === 0) {
        setStatus("История уже пуста.");
        return;
    }

    const confirmed =
        confirm(
            "Удалить всю историю моделей?\n\nЭто действие нельзя отменить."
        );

    if (!confirmed) {
        return;
    }

    historyItems = [];

    saveHistory();
    renderHistory();

    setStatus(
        "История моделей очищена."
    );
}

clearHistoryButton.addEventListener(
    "click",
    clearHistory
);

function addToHistory(description, xml) {
    const firstLine =
        description
            .split("\n")
            .map(line => line.trim())
            .find(line => line.length > 0);

    const name =
        firstLine ||
        "Без названия";

    const item = {
        id:
            Date.now().toString(),

        name:
            name.length > 45
                ? name.substring(0, 45) + "..."
                : name,

        description:
            description,

        xml:
            xml,

        time:
            new Date().toLocaleString(
                "ru-RU",
                {
                    day: "2-digit",
                    month: "2-digit",
                    hour: "2-digit",
                    minute: "2-digit"
                }
            )
    };

    historyItems.unshift(item);

    // Храним максимум 10 моделей
    historyItems =
        historyItems.slice(0, 10);

    saveHistory();
    renderHistory();
}
// =========================================================
// GENERATE BPMN
// =========================================================

generateButton.addEventListener("click", async () => {
    const description =
        descriptionInput.value.trim();

    if (!description) {
        setStatus(
            "Сначала введите описание бизнес-процесса.",
            "error"
        );

        return;
    }

    setLoading(
        true,
        "GigaChat формирует BPMN-процесс..."
    );

    try {
        const response = await fetch(
            "/api/bpmn/generate",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    description: description
                })
            }
        );

        if (!response.ok) {
            const errorText =
                await response.text();

            throw new Error(
                errorText || "Ошибка сервера"
            );
        }

        const xml =
            await response.text();
        addToHistory(
            description,
            xml
        );
        console.log("Полученный BPMN XML:");
        console.log(xml);

        await modeler.clear();
        await modeler.importXML(xml);

        const canvas =
            modeler.get("canvas");

        canvas.zoom("fit-viewport");

        lastCheckResult = null;

        if (fixButton) {
            fixButton.disabled = true;
        }

        checkResultContainer.classList.add("hidden");
        checkResultContainer.innerHTML = "";

        setStatus(
            "Диаграмма успешно сгенерирована.",
            "success"
        );

    } catch (error) {
        console.error(error);

        setStatus(
            "Ошибка генерации: " + error.message,
            "error"
        );

    } finally {
        setLoading(false);
    }
});


// =========================================================
// CANVAS
// =========================================================

function getCanvas() {
    return modeler.get("canvas");
}


// =========================================================
// DELETE SELECTED ELEMENTS
// =========================================================

function deleteSelected() {
    const selection =
        modeler.get("selection");

    const selected =
        selection.get();

    if (!selected.length) {
        setStatus(
            "Сначала выберите элемент.",
            "error"
        );

        return;
    }

    const modeling =
        modeler.get("modeling");

    modeling.removeElements(selected);

    lastCheckResult = null;

    if (fixButton) {
        fixButton.disabled = true;
    }

    setStatus("Элемент удалён.");
}

document
    .getElementById("deleteElement")
    .addEventListener("click", deleteSelected);


// =========================================================
// DELETE KEY
// =========================================================

document.addEventListener("keydown", (event) => {
    if (
        event.key !== "Delete" &&
        event.key !== "Backspace"
    ) {
        return;
    }

    const target =
        event.target;

    if (
        target.tagName === "TEXTAREA" ||
        target.tagName === "INPUT"
    ) {
        return;
    }

    deleteSelected();
});


// =========================================================
// UNDO
// =========================================================

document
    .getElementById("undo")
    .addEventListener("click", () => {
        const commandStack =
            modeler.get("commandStack");

        if (commandStack.canUndo()) {
            commandStack.undo();

            setStatus(
                "Изменение отменено."
            );
        }
    });


// =========================================================
// REDO
// =========================================================

document
    .getElementById("redo")
    .addEventListener("click", () => {
        const commandStack =
            modeler.get("commandStack");

        if (commandStack.canRedo()) {
            commandStack.redo();

            setStatus(
                "Изменение восстановлено."
            );
        }
    });


// =========================================================
// ZOOM IN
// =========================================================

function zoomIn() {
    const canvas =
        getCanvas();

    canvas.zoom(
        canvas.zoom() + 0.2
    );
}

document
    .getElementById("zoomIn")
    .addEventListener("click", zoomIn);

document
    .getElementById("zoomIn2")
    .addEventListener("click", zoomIn);


// =========================================================
// ZOOM OUT
// =========================================================

function zoomOut() {
    const canvas =
        getCanvas();

    canvas.zoom(
        Math.max(
            0.2,
            canvas.zoom() - 0.2
        )
    );
}

document
    .getElementById("zoomOut")
    .addEventListener("click", zoomOut);

document
    .getElementById("zoomOut2")
    .addEventListener("click", zoomOut);


// =========================================================
// FIT DIAGRAM
// =========================================================

function fitDiagram() {
    const canvas =
        getCanvas();

    canvas.zoom("fit-viewport");
}

document
    .getElementById("zoomFit")
    .addEventListener("click", fitDiagram);

document
    .getElementById("fit2")
    .addEventListener("click", fitDiagram);


// =========================================================
// DOWNLOAD BPMN
// =========================================================

async function downloadBpmn() {
    try {
        const result =
            await modeler.saveXML({
                format: true
            });

        const blob =
            new Blob(
                [result.xml],
                {
                    type: "application/xml"
                }
            );

        const url =
            URL.createObjectURL(blob);

        const link =
            document.createElement("a");

        link.href = url;
        link.download = "process.bpmn";

        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        URL.revokeObjectURL(url);

        setStatus(
            "BPMN-файл успешно скачан.",
            "success"
        );

    } catch (error) {
        console.error(error);

        setStatus(
            "Ошибка сохранения BPMN: " +
            error.message,
            "error"
        );
    }
}

document
    .getElementById("downloadBpmn")
    .addEventListener("click", downloadBpmn);


// =========================================================
// CHECK BPMN
// =========================================================

async function checkBpmn() {
    checkResultContainer.classList.remove("hidden");

    checkResultContainer.innerHTML = `
        <div class="check-title">
            🔍 Проверка BPMN...
        </div>
    `;

    setStatus(
        "Проверяем BPMN через GigaChat..."
    );

    checkButton.disabled = true;

    if (fixButton) {
        fixButton.disabled = true;
    }

    try {
        const result =
            await modeler.saveXML({
                format: true
            });

        const response =
            await fetch(
                "/api/bpmn/check",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        bpmn_xml: result.xml,
                        process_description: descriptionInput.value.trim()
                    })
                }
            );

        const data =
            await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail ||
                "Не удалось проверить BPMN"
            );
        }

        lastCheckResult = data;

        renderCheckResult(data);

        if (
            !data.valid &&
            (
                (data.errors && data.errors.length > 0) ||
                (data.warnings && data.warnings.length > 0)
            )
        ) {
            if (fixButton) {
                fixButton.disabled = false;
            }

            setStatus(
                "В BPMN найдены проблемы."
            );

        } else {
            if (fixButton) {
                fixButton.disabled = true;
            }

            setStatus(
                "BPMN успешно прошёл проверку.",
                "success"
            );
        }

    } catch (error) {
        console.error(error);

        checkResultContainer.innerHTML = `
            <div class="check-title check-error">
                ❌ Ошибка проверки
            </div>

            <div class="check-item">
                ${escapeHtml(error.message)}
            </div>
        `;

        setStatus(
            "Ошибка проверки BPMN.",
            "error"
        );

    } finally {
        checkButton.disabled = false;
    }
}

checkButton.addEventListener(
    "click",
    checkBpmn
);


// =========================================================
// AUTOMATIC BPMN FIX
// =========================================================

async function fixBpmn() {
    if (!lastCheckResult) {
        setStatus(
            "Сначала выполните проверку BPMN.",
            "error"
        );

        return;
    }

    setStatus(
        "GigaChat исправляет BPMN-модель..."
    );

    fixButton.disabled = true;
    checkButton.disabled = true;

    try {
        const result =
            await modeler.saveXML({
                format: true
            });

        const response =
            await fetch(
                "/api/bpmn/fix",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        bpmn_xml: result.xml,
                        check_result: lastCheckResult
                    })
                }
            );

        const responseText =
            await response.text();

        if (!response.ok) {
            let errorMessage =
                responseText;

            try {
                const errorData =
                    JSON.parse(responseText);

                errorMessage =
                    errorData.detail ||
                    errorMessage;

            } catch {
                // Ответ не является JSON
            }

            throw new Error(
                errorMessage ||
                "Не удалось исправить BPMN"
            );
        }

        await modeler.clear();
        await modeler.importXML(responseText);

        getCanvas().zoom("fit-viewport");

        setStatus(
            "Модель исправлена. Выполняется повторная проверка..."
        );

        const updatedResult =
            await modeler.saveXML({
                format: true
            });

        const checkResponse =
            await fetch(
                "/api/bpmn/check",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        bpmn_xml: updatedResult.xml,
                        process_description: descriptionInput.value.trim()
                    })
                }
            );

        const newCheckResult =
            await checkResponse.json();

        if (!checkResponse.ok) {
            throw new Error(
                newCheckResult.detail ||
                "Ошибка повторной проверки"
            );
        }

        lastCheckResult =
            newCheckResult;

        renderCheckResult(
            newCheckResult
        );

        if (newCheckResult.valid) {
            setStatus(
                "Готово. BPMN-модель исправлена.",
                "success"
            );

            fixButton.disabled = true;

        } else {
            setStatus(
                "Некоторые проблемы остались.",
                "error"
            );

            fixButton.disabled = false;
        }

    } catch (error) {
        console.error(error);

        checkResultContainer.classList.remove("hidden");

        checkResultContainer.innerHTML = `
            <div class="check-title check-error">
                ❌ Ошибка автоматического исправления
            </div>

            <div class="check-item">
                ${escapeHtml(error.message)}
            </div>
        `;

        setStatus(
            "Не удалось автоматически исправить BPMN.",
            "error"
        );

        fixButton.disabled = false;

    } finally {
        checkButton.disabled = false;
    }
}

fixButton.addEventListener(
    "click",
    fixBpmn
);


// =========================================================
// RENDER CHECK RESULT
// =========================================================

function renderCheckResult(data) {
    const container =
        document.getElementById("check-result");

    let html = "";

    if (data.valid) {
        html += `
            <div class="check-title check-success">
                ✅ BPMN-модель корректна
            </div>
        `;

    } else {
        html += `
            <div class="check-title check-error">
                ❌ Найдены проблемы
            </div>
        `;
    }

    if (
        data.errors &&
        data.errors.length > 0
    ) {
        html += `
            <div class="check-section">
                <div class="check-section-title check-error">
                    Ошибки
                </div>
        `;

        for (const error of data.errors) {
            html += `
                <div class="check-item">
                    • ${escapeHtml(error)}
                </div>
            `;
        }

        html += `
            </div>
        `;
    }

    if (
        data.warnings &&
        data.warnings.length > 0
    ) {
        html += `
            <div class="check-section">
                <div class="check-section-title check-warning">
                    Предупреждения
                </div>
        `;

        for (const warning of data.warnings) {
            html += `
                <div class="check-item">
                    • ${escapeHtml(warning)}
                </div>
            `;
        }

        html += `
            </div>
        `;
    }

    if (
        data.suggestions &&
        data.suggestions.length > 0
    ) {
        html += `
            <div class="check-section">
                <div class="check-section-title check-suggestion">
                    Рекомендации
                </div>
        `;

        for (const suggestion of data.suggestions) {
            html += `
                <div class="check-item">
                    • ${escapeHtml(suggestion)}
                </div>
            `;
        }

        html += `
            </div>
        `;
    }

    if (
        (!data.errors ||
            data.errors.length === 0) &&

        (!data.warnings ||
            data.warnings.length === 0) &&

        (!data.suggestions ||
            data.suggestions.length === 0)
    ) {
        html += `
            <div class="check-item">
                Дополнительных замечаний нет.
            </div>
        `;
    }

    container.innerHTML = html;
}


// =========================================================
// ESCAPE HTML
// =========================================================

function escapeHtml(text) {
    const div =
        document.createElement("div");

    div.textContent =
        String(text);

    return div.innerHTML;
}


// =========================================================
// CTRL + Z / CTRL + Y
// =========================================================

window.addEventListener("keydown", (event) => {
    const commandStack =
        modeler.get("commandStack");

    if (
        event.ctrlKey &&
        event.shiftKey &&
        event.key.toLowerCase() === "z"
    ) {
        event.preventDefault();

        if (commandStack.canRedo()) {
            commandStack.redo();

            setStatus(
                "Изменение восстановлено."
            );
        }

        return;
    }

    if (
        event.ctrlKey &&
        !event.shiftKey &&
        event.key.toLowerCase() === "z"
    ) {
        event.preventDefault();

        if (commandStack.canUndo()) {
            commandStack.undo();

            setStatus(
                "Изменение отменено."
            );
        }

        return;
    }

    if (
        event.ctrlKey &&
        event.key.toLowerCase() === "y"
    ) {
        event.preventDefault();

        if (commandStack.canRedo()) {
            commandStack.redo();

            setStatus(
                "Изменение восстановлено."
            );
        }
    }
});


// =========================================================
// EMPTY BPMN MODEL
// =========================================================

const emptyBpmn = `<?xml version="1.0" encoding="UTF-8"?>

<bpmn:definitions
    xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
    xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
    xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
    xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
    xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
    id="Definitions_1"
    targetNamespace="http://bpmn.io/schema/bpmn">

    <bpmn:process
        id="Process_1"
        name="Новый процесс"
        isExecutable="false">
    </bpmn:process>

    <bpmndi:BPMNDiagram id="BPMNDiagram_1">
        <bpmndi:BPMNPlane
            id="BPMNPlane_1"
            bpmnElement="Process_1">
        </bpmndi:BPMNPlane>
    </bpmndi:BPMNDiagram>

</bpmn:definitions>
`;


// =========================================================
// INITIALIZE BPMN
// =========================================================

async function initializeBpmn() {
    try {
        await modeler.importXML(emptyBpmn);

        getCanvas().zoom("fit-viewport");

        setStatus(
            "Готово к созданию BPMN-модели."
        );

    } catch (error) {
        console.error(
            "Ошибка инициализации BPMN:",
            error
        );

        setStatus(
            "Ошибка загрузки BPMN-редактора.",
            "error"
        );
    }
}
function setEditorLoading(isLoading) {
    const editorButtons = [
        "undo",
        "redo",
        "deleteElement",
        "downloadBpmn",
        "checkBpmn",
        "fixBpmn",
        "zoomIn",
        "zoomOut",
        "zoomFit",
        "zoomIn2",
        "zoomOut2",
        "fit2"
    ];

    editorButtons.forEach((id) => {
        const button = document.getElementById(id);

        if (button) {
            button.disabled = isLoading;
        }
    });
}

// =========================================================
// IMPORT BPMN
// =========================================================

importBpmnButton.addEventListener(
    "click",
    () => {
        bpmnFileInput.click();
    }
);


bpmnFileInput.addEventListener(
    "change",
    async (event) => {

        const file =
            event.target.files[0];

        if (!file) {
            return;
        }

        try {

            setStatus(
                "Импортируем BPMN-модель..."
            );

            importBpmnButton.disabled = true;

            const xml =
                await file.text();

            // Базовая проверка файла
            if (
                !xml.includes("<bpmn:definitions") &&
                !xml.includes("<definitions")
            ) {
                throw new Error(
                    "Файл не содержит BPMN 2.0 definitions."
                );
            }

            // Загружаем модель в bpmn-js
            await modeler.clear();

            await modeler.importXML(
                xml
            );

            // Подгоняем диаграмму под экран
            getCanvas().zoom(
                "fit-viewport"
            );

            // Импортированная модель становится
            // текущей моделью
            lastCheckResult = null;

            if (fixButton) {
                fixButton.disabled = true;
            }

            checkResultContainer.classList.add(
                "hidden"
            );

            checkResultContainer.innerHTML = "";

            // Добавляем модель в историю
            addToHistory(
                file.name,
                xml
            );

            setStatus(
                `Модель "${file.name}" успешно импортирована.`,
                "success"
            );

        } catch (error) {

            console.error(
                "Ошибка импорта BPMN:",
                error
            );

            setStatus(
                "Не удалось импортировать BPMN: " +
                error.message,
                "error"
            );

        } finally {

            importBpmnButton.disabled = false;

            // Позволяет снова выбрать тот же файл
            bpmnFileInput.value = "";
        }
    }
);


initializeBpmn();
renderHistory();
