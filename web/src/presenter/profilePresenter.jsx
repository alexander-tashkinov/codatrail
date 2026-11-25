import { defineComponent, reactive, onMounted } from 'vue';
import { ProfileView } from '../view/profileView.jsx';
import { useRouter } from "vue-router";
import { initAuthListener, signOutUser } from "../firebase/firebaseAuth.js";
import { getAllProgress } from "../model/ProgressModel.js";
import * as fbModel from "../firebase/firestoreModel.js";

const profileState = reactive({
    user: null,
    profileKey: null,
    progressList: [],
    completedLevels: 0,
    totalStars: 0,
    totalScore: 0,
    isLoading: true,
    errorMessage: null
});

export const ProfilePresenter = defineComponent({
    name: "ProfilePresenter",

    setup() {
        const router = useRouter();

        //  räkna stats
        function calculateStats(progress) {
            profileState.completedLevels = progress.length;

            profileState.totalStars = progress.reduce(function(sum, item){
                return sum + (item.stars || 0);
            }, 0);

            profileState.totalScore = progress.reduce(function(sum, item){
                return sum + (item.score || 0);
            }, 0);
        }

        // hämta progress
        async function loadProgressACB(uid){
            profileState.isLoading = true;

            try {
                const progress = await getAllProgress(uid);
                profileState.progressList = progress;

                calculateStats(progress);
            } catch(err){
                console.error(err);
                profileState.errorMessage = "Could not load progress";
            }

            profileState.isLoading = false;
        }

        // navigation
        function handleGoHome(){
            router.push("/home");
        }

        function handleSignOutACB(){
            signOutUser().then(function(res){
                if(res && res.error){
                    console.error("Error signing out:", res.errorMessage);
                    return;
                }

                profileState.user = null;
                router.push("/login");
            });
        }

        // auth listener
        onMounted(function(){
            initAuthListener(async function(user){
                profileState.user = user;
                if(!user){
                    router.push("/login");
                    return;
                }
                profileState.profileKey = await fbModel.ensureUserProfileKey(user.uid, {
                  email: user.email,
                  displayName: user.displayName,
                });
                loadProgressACB(user.uid);
            });
        });

        return () => (
            <ProfileView
                user={profileState.user}
                profileKey={profileState.profileKey}
                progressList={profileState.progressList}
                completedLevels={profileState.completedLevels}
                totalStars={profileState.totalStars}
                totalScore={profileState.totalScore}
                isLoading={profileState.isLoading}
                errorMessage={profileState.errorMessage}
                onGoHome={handleGoHome}
                onSignOut={handleSignOutACB}
            />
        );
    }
});

export default ProfilePresenter;