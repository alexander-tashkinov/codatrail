/*

  Vad Alex har gjort:
  
  16-04-2026
  - Lagt till realtidslyssnare med listenToGameSession() och listenToGameResult() så att
    webben uppdateras automatiskt när Raspberry Pi skriver tillbaka resultat till Firebase.
  - Lagt till onUnmounted för att stänga Firebase-lyssnare när komponenten lämnas.
  - Lagt till gameStatus, score, stars, success och lastLevel i homeState för att
    hålla koll på speldata från Pi i realtid.
  - Skickar ny speldata som props till HomepageView.

  23-04-2026
  - Lagt till realtidslyssnare för spelsessioner och resultat från Raspberry Pi.
  - Lagt till handleStartLevel() som skriver vald level till Firebase så Pi kan starta spelet.
  - Sparar spelarens progress i Firestore när Pi skickar tillbaka resultat.
  
  Varför:
  - Realtidslyssnarna gör att spelaren ser sitt resultat direkt utan att ladda om sidan.
  - onUnmounted är nödvändigt för att undvika minnesläckor när lyssnare inte stängs.
  - All speldata ska hanteras i presentern och skickas ner till vyn via props.
*/

import { defineComponent, reactive, onMounted, onUnmounted } from "vue";
import { HomepageView } from "../view/homepageView.jsx";
import { useRouter } from "vue-router";
import { initAuthListener, signOutUser } from "../firebase/firebaseAuth.js";
import {
  listenToGameSession,
  listenToGameResult
} from "../model/GameSessionModel.js";

const homeState = reactive({
  user: null,

  gameStatus: null,
  score: null,
  stars: null,
  success: null,
  lastLevel: null,

  gameError: null
});

export const HomepagePresenter = defineComponent({
  name: "HomepagePresenter",

  setup() {
    const router = useRouter();

    let unsubscribeSession = null;
    let unsubscribeResult = null;

    function handleChooseLevel() {
      router.push("/levels");
    }

    function handleProfile() {
      router.push("/profile");
    }

    function handleChooseTutorial() {
      router.push("/tutorials");
    }

    function handleHowToPlay() {
      router.push("/how-to-play");
    }

    function handleLeaderboard() {
      router.push("/score");
    }

    function handleChooseColor() {
      router.push("/color");
    }

    function setGameErrorACB(message) {
      homeState.gameError = message;
    }

    function clearOldListenersACB() {
      if (unsubscribeSession) {
        unsubscribeSession();
        unsubscribeSession = null;
      }

      if (unsubscribeResult) {
        unsubscribeResult();
        unsubscribeResult = null;
      }
    }

    function handleSignOutACB() {
      signOutUser().then(function signOutDoneACB(res) {
        if (res && res.error) {
          console.error("Error signing out:", res.errorMessage);
          setGameErrorACB("Kunde inte logga ut. Försök igen.");
          return;
        }

        clearOldListenersACB();
        homeState.user = null;
        router.push("/login");
      });
    }

    function getLevelName(levelId) {
      if (levelId === "map.txt") return "Level 1";
      if (levelId === "map2.txt") return "Level 2";
      if (levelId === "map3.txt") return "Level 3";
      if (levelId === "map4.txt") return "Level 4";

      if (levelId === "tutorial1.txt") return "Tutorial 1";
      if (levelId === "tutorial2.txt") return "Tutorial 2";
      if (levelId === "tutorial3.txt") return "Tutorial 3";

      return levelId || "Level";
    }

    onMounted(function mountedACB() {
      initAuthListener(function authListenerACB(user) {
        homeState.user = user;

        clearOldListenersACB();

        if (!user) {
          router.push("/login");
          return;
        }

        unsubscribeSession = listenToGameSession(
          user.uid,
          function onSessionUpdateACB(session) {
            homeState.gameStatus = session.status;
            homeState.lastLevel = session.selectedLevel || session.levelId || null;
          }
        );

        unsubscribeResult = listenToGameResult(
          user.uid,
          function onResultUpdateACB(result) {
            if (result.success === null || result.success === undefined) {
              return;
            }

            homeState.score = result.score ?? 0;
            homeState.stars = result.stars ?? 0;
            homeState.success = result.success;

            homeState.lastLevel =
              result.levelId ||
              result.selectedLevel ||
              homeState.lastLevel;

            homeState.gameStatus = "finished";
          }
        );
      });
    });

    onUnmounted(function unmountedACB() {
      clearOldListenersACB();
    });

    return () => (
      <HomepageView
        onChooseLevel={handleChooseLevel}
        onChooseTutorial={handleChooseTutorial}
        onProfile={handleProfile}
        onLeaderboard={handleLeaderboard}
        onSignOut={handleSignOutACB}
        onChooseColor={handleChooseColor}
        user={homeState.user}
        gameStatus={homeState.gameStatus}
        score={homeState.score}
        stars={homeState.stars}
        success={homeState.success}
        lastLevel={homeState.lastLevel}
        levelName={getLevelName(homeState.lastLevel)}
        gameError={homeState.gameError}
        onHowToPlay={handleHowToPlay}
      />
    );
  }
});

export default HomepagePresenter;