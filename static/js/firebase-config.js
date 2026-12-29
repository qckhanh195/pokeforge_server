
import { initializeApp } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js";
import { getAuth } from "https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js";

const firebaseConfig = {
    apiKey: "AIzaSyARtwchKtyzEWbW7_Wh8HUpW3nxkZh1MjI",
    authDomain: "pokeforge-28d92.firebaseapp.com",
    projectId: "pokeforge-28d92",
    storageBucket: "pokeforge-28d92.firebasestorage.app",
    messagingSenderId: "235975978467",
    appId: "1:235975978467:web:363beed58a35fbc7c9c4d6",
    measurementId: "G-LFSNB6VCXC"
};

const app = initializeApp(firebaseConfig);

const auth = getAuth(app);

export { app, auth };
