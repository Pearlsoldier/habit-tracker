function toggleTask(taskId, element) {
    fetch('/toggle/' + taskId, {
        method: 'POST'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            if (data.is_completed) {
                element.classList.add('completed');
            } else {
                element.classList.remove('completed');
            }
        }
    })
    .catch(error => console.error('Error:', error));
}