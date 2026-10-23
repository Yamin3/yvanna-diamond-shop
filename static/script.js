
document.addEventListener("DOMContentLoaded", () => {
    const cards = document.querySelectorAll(".package-card");
    const packageSelect = document.getElementById("package_id");
    const orderForm = document.getElementById("order-form");
    const message = document.getElementById("form-message");

    function selectPackage(card) {
        const packageId = card.dataset.packageId;

        // Package Card အားလုံးကို အရင် unselect လုပ်မယ်
        cards.forEach((item) => {
            item.classList.remove("selected");
            item.setAttribute("aria-pressed", "false");

            const button = item.querySelector(".select-button");
            button.textContent = "Select Package";
        });

        // ရွေးထားတဲ့ Card ကို Selected ပြောင်းမယ်
        card.classList.add("selected");
        card.setAttribute("aria-pressed", "true");
        card.querySelector(".select-button").textContent = "✓ Selected";

        // Order Form နဲ့ Package ကို ချိတ်မယ်
        packageSelect.value = packageId;

        // Order Form ရှိရာကို ရွှေ့မယ်
        message.textContent = "";
        document.getElementById("order").scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    cards.forEach((card) => {
        card.addEventListener("click", () => {
            selectPackage(card);
        });

        card.addEventListener("keydown", (event) => {
            if (event.key === "Enter" || event.key === " ") {
                event.preventDefault();
                selectPackage(card);
            }
        });
    });

    // Dropdown မှ Package ပြောင်းလျှင် Card ကိုပါ ပြောင်းမယ်
    packageSelect.addEventListener("change", () => {
        const selectedCard = Array.from(cards).find(
            (card) => card.dataset.packageId === packageSelect.value
        );

        if (selectedCard) {
            cards.forEach((card) => {
                card.classList.remove("selected");
                card.setAttribute("aria-pressed", "false");
                card.querySelector(".select-button").textContent =
                    "Select Package";
            });

            selectedCard.classList.add("selected");
            selectedCard.setAttribute("aria-pressed", "true");
            selectedCard.querySelector(".select-button").textContent =
                "✓ Selected";
        }
    });

    // Form Validation
    orderForm.addEventListener("submit", (event) => {
        const userId = document.getElementById("user_id").value.trim();
        const serverId = document.getElementById("server_id").value.trim();

        message.textContent = "";

        if (!/^\d+$/.test(userId) || !/^\d+$/.test(serverId)) {
            event.preventDefault();
            message.textContent =
                "User ID နဲ့ Server ID မှာ ဂဏန်းများကိုသာ ထည့်ပါ။";
            return;
        }

        if (userId.length > 30 || serverId.length > 30) {
            event.preventDefault();
            message.textContent = "ID သည် ရှည်လွန်းနေပါသည်။";
        }
    });
});
