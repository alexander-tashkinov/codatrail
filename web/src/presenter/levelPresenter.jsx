import { defineComponent, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import { LevelView } from "../view/levelView.jsx";
import { initAuthListener } from "../firebase/firebaseAuth.js";

const state = reactive({
  user: null,
  levels: [
    { id: "map.txt", name: "Level 1"},
    { id: "map2.txt", name: "Level 2" },
    { id: "map3.txt", name: "Level 3" },
    { id: "map4.txt", name: "Level 4" }
  ]
});

export default defineComponent({
  setup(){
    const router = useRouter();

    //Nytt: om användaren inte är inloggad, skicka till login när de försöker starta en level
    function handleSelectLevel(levelId){
      if(!state.user){
        router.push("/login");
        return;
      }
      router.push(`/difficulty/${levelId}`);
    }

    function handleGoHome(){
      router.push("/home");
    }

    onMounted(() => {
      initAuthListener((user)=>{
        state.user = user;
      });
    });

    return () => (
      <LevelView
        levels={state.levels}
        onSelectLevel={handleSelectLevel}
        onGoHome={handleGoHome}
      />
    );
  }
});