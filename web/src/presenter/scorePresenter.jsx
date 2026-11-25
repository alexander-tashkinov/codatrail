import { defineComponent, ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { ScoreView } from '../view/scoreView.jsx';
import { getAllProgress, getGlobalLeaderboard } from '../model/ProgressModel.js';
import { initAuthListener } from '../firebase/firebaseAuth.js';

export const ScorePresenter = defineComponent({
  name: "ScorePresenter",
  

  setup() {
    const router = useRouter();
    const totalScore = ref(0);
    const completedLevels = ref([]);
    const leaderboard = ref([]);

    function handleBack() {
      router.push("/home");
    }

    onMounted(() => {
      initAuthListener(async function(user) {
        if (!user) {
          router.push("/login");
          return;
        }

        const progress = await getAllProgress(user.uid);

        const levelNames = {
          "map.txt": "1",
          "map2.txt": "2",
          "map3.txt": "3",
          "map4.txt": "4"
        };

         completedLevels.value = progress.map(function(p) {
           return {
             id: levelNames[p.id] || p.id,
             name: "",
             stars: p.stars ?? 0,
             score: p.bestScore ?? 0,
          };
        });

        totalScore.value = completedLevels.value.reduce(function(sum, l) {
          return sum + l.score;
        }, 0);

        leaderboard.value = await getGlobalLeaderboard();
      });
    });

    return () => (
      <ScoreView
        totalScore={totalScore.value}
        completedLevels={completedLevels.value}
        leaderboard={leaderboard.value}
        onBack={handleBack}
      />
    );
  },
});