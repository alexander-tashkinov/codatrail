/* Difficulty presenter för tutorial mode. */
import { defineComponent, reactive, onMounted } from "vue";
import { useRouter, useRoute } from "vue-router";
import { TutorialDifficultyView } from "../view/tutorialDifficultyView.jsx";
import { startGameSession } from "../model/GameSessionModel.js";
import { initAuthListener } from "../firebase/firebaseAuth.js";
import * as fbModel from "../firebase/firestoreModel.js";

const state = reactive({
  user: null,
  profileKey: null,

  tutorialDifficulties: [
    {
      id: "easy",
      name: "Easy",
      description: "Ghost preview of final position"
    },
    {
      id: "normal",
      name: "Intermediate",
      description: "Direction indicator in lower corner"
    },
    {
      id: "hard",
      name: "Advanced",
      description: "No clues!"
    }
  ],

  isLoading: false,
  errorMessage: null,
  successMessage: null
});

const TutorialDifficultyPresenter = defineComponent({
  name: "TutorialDifficultyPresenter",

  setup() {
    const router = useRouter();
    const route = useRoute();

    const tutorialId = route.params.tutorialId;

    let tutorialName = "Tutorial";

    if (tutorialId === "tutorial1.txt") {
      tutorialName = "Tutorial 1 - Basic movement";
    }

    if (tutorialId === "tutorial2.txt") {
      tutorialName = "Tutorial 2 - Loops";
    }

    if (tutorialId === "tutorial3.txt") {
      tutorialName = "Tutorial 3 - Keys and enemies";
    }

    async function handleSelectTutorialDifficulty(difficultyId) {
      if (!state.user) {
        state.errorMessage = "Du måste vara inloggad.";
        return;
      }

      if (!state.profileKey) {
        state.errorMessage = "Ingen Game Code hittades.";
        return;
      }

      state.isLoading = true;
      state.errorMessage = null;
      state.successMessage = null;

      try {
        await startGameSession(
          state.user.uid,
          tutorialId,
          difficultyId,
          state.profileKey
        );

        state.successMessage =
          "Tutorial vald! Starta spelet och skriv in din Game Code.";
      } catch (error) {
        console.error(error);
        state.errorMessage = "Kunde inte välja tutorial.";
      } finally {
        state.isLoading = false;
      }
    }

    function handleGoTutorials() {
      router.push("/tutorials");
    }

    function handleGoHome() {
      router.push("/home");
    }

    onMounted(() => {
      initAuthListener(async (user) => {
        state.user = user;

        if (!user) {
          router.push("/login");
          return;
        }

        state.profileKey = await fbModel.ensureUserProfileKey(user.uid, {
          email: user.email,
          displayName: user.displayName
        });
      });
    });

    return () => (
      <TutorialDifficultyView
        tutorialDifficulties={state.tutorialDifficulties}
        tutorialId={tutorialId}
        tutorialName={tutorialName}
        profileKey={state.profileKey}
        isLoading={state.isLoading}
        errorMessage={state.errorMessage}
        successMessage={state.successMessage}
        onSelectTutorialDifficulty={handleSelectTutorialDifficulty}
        onGoTutorials={handleGoTutorials}
        onGoHome={handleGoHome}
      />
    );
  }
});

export default TutorialDifficultyPresenter;