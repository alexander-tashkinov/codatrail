import { defineComponent, reactive, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { DifficultyView } from "../view/difficultyView.jsx";
import { startGameSession } from "../model/GameSessionModel.js";
import { initAuthListener } from "../firebase/firebaseAuth.js";
import * as fbModel from "../firebase/firestoreModel.js";

const state = reactive({
  user: null,
  profileKey: null,

  difficulties: [
    { id: "easy", name: "Easy" },
    { id: "normal", name: "Normal" },
    { id: "hard", name: "Hard" }
  ],

  isLoading: false,
  errorMessage: null,
  successMessage: null
});

export default defineComponent({
  name: "DifficultyPresenter",

  setup() {
    const router = useRouter();
    const route = useRoute();

    const levelId = route.params.levelId;

    const levelName =
      levelId === "map.txt" ? "Level 1" :
      levelId === "map2.txt" ? "Level 2" :
      levelId === "map3.txt" ? "Level 3" :
      levelId === "map4.txt" ? "Level 4" :
      "Level";

    async function handleSelectDifficulty(difficulty) {
      if (!state.user) {
        state.errorMessage = "Du måste vara inloggad.";
        return;
      }

      if (!state.profileKey) {
        state.errorMessage = "Ingen Game Code hittades. Gå till Profile först.";
        return;
      }

      if (!levelId) {
        state.errorMessage = "Ingen level vald.";
        return;
      }

      state.isLoading = true;
      state.errorMessage = null;
      state.successMessage = null;

      try {
        await startGameSession(
          state.user.uid,
          levelId,
          difficulty,
          state.profileKey
        );

        state.successMessage =
          "Level vald! Starta spelet och skriv in din Game Code.";
      } catch (error) {
        console.error("Kunde inte skapa session:", error);
        state.errorMessage = "Kunde inte välja level. Försök igen.";
      } finally {
        state.isLoading = false;
      }
    }

    function handleGoLevels() {
      router.push("/levels");
    }

    function handleGoHome() {
      router.push("/home");
    }

    onMounted(function mountedACB() {
      initAuthListener(async function authListenerACB(user) {
        state.user = user;

        if (!user) {
          router.push("/login");
          return;
        }

        try {
          state.profileKey = await fbModel.ensureUserProfileKey(user.uid, {
            email: user.email,
            displayName: user.displayName
          });
        } catch (error) {
          console.error("Kunde inte hämta Game Code:", error);
          state.errorMessage = "Kunde inte hämta Game Code.";
        }
      });
    });

    return () => (
      <DifficultyView
        difficulties={state.difficulties}
        levelId={levelId}
        levelName={levelName}
        profileKey={state.profileKey}
        isLoading={state.isLoading}
        errorMessage={state.errorMessage}
        successMessage={state.successMessage}
        onSelectDifficulty={handleSelectDifficulty}
        onGoLevels={handleGoLevels}
        onGoHome={handleGoHome}
      />
    );
  }
});