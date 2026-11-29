document.addEventListener('DOMContentLoaded', function () {

    function fillSelect(select, data, keepValue) {
        var selected = keepValue ? select.value : '';
        select.innerHTML = '<option value="">---------</option>';
        data.forEach(function (item) {
            var opt = document.createElement('option');
            opt.value = item.id;
            opt.textContent = item.name;
            if (String(item.id) === String(selected)) {
                opt.selected = true;
            }
            select.appendChild(opt);
        });
    }

    // School: Class -> Subject
    var classSelect = document.getElementById('id_school_class');
    var subjectSelect = document.getElementById('id_subject');

    if (classSelect && subjectSelect) {
        classSelect.addEventListener('change', function () {
            if (!classSelect.value) {
                fillSelect(subjectSelect, [], false);
                return;
            }
            fetch('/ajax/subjects/?class_id=' + classSelect.value)
                .then(function (r) { return r.json(); })
                .then(function (data) { fillSelect(subjectSelect, data, false); });
        });
    }

    // College: University -> Course -> Subject
    var uniSelect = document.getElementById('id_university');
    var courseSelect = document.getElementById('id_course');

    if (uniSelect && courseSelect) {
        uniSelect.addEventListener('change', function () {
            if (!uniSelect.value) {
                fillSelect(courseSelect, [], false);
                if (subjectSelect) fillSelect(subjectSelect, [], false);
                return;
            }
            fetch('/college/ajax/courses/?university_id=' + uniSelect.value)
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    fillSelect(courseSelect, data, false);
                    if (subjectSelect) fillSelect(subjectSelect, [], false);
                });
        });
    }

    if (courseSelect && subjectSelect) {
        courseSelect.addEventListener('change', function () {
            if (!courseSelect.value) {
                fillSelect(subjectSelect, [], false);
                return;
            }
            fetch('/college/ajax/subjects/?course_id=' + courseSelect.value)
                .then(function (r) { return r.json(); })
                .then(function (data) { fillSelect(subjectSelect, data, false); });
        });
    }
});