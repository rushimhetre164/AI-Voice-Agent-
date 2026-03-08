function updateUI() {
    const statusBox = document.getElementById("status-box");
    const card = document.getElementById("main-card");

    fetch("http://localhost:5000/status")
    .then(response => response.json())
    .then(data => {
        if (data.active) {
            statusBox.innerText = "💤 AWAKE"; // Fixed emoji
            statusBox.className = "awake";
            card.style.borderColor = "#1a73e8";
        } else {
            statusBox.innerText = "😴 SLEEPING"; // Fixed emoji
            statusBox.className = "sleeping";
            card.style.borderColor = "#e0e0e0";
        }
    })
    .catch(error => {
        statusBox.innerText = "🔴 OFFLINE";
        statusBox.className = "offline";
        console.log("Check if agent.py is running!");
    });
}

setInterval(updateUI, 1000);
updateUI();