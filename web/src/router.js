import { createRouter, createWebHashHistory } from "vue-router";
import LoginPresenter from "./presenter/loginPresenter.jsx";
import HomepagePresenter from "./presenter/homepagePresenter.jsx";
import  ProfilePresenter  from "./presenter/profilePresenter.jsx";
import LevelPresenter from "./presenter/levelPresenter.jsx";
import { ScorePresenter } from "./presenter/scorePresenter.jsx";
import DifficultyPresenter from "./presenter/difficultyPresenter.jsx";
import { UsernamePresenter } from "./presenter/usernamePresenter.jsx";
import TutorialPresenter   from "./presenter/tutorialPresenter.jsx";
import  TutorialDifficultyPresenter  from "./presenter/tutorialDifficultyPresenter.jsx";
import { ColorPickerPresenter } from "./presenter/colorPickerPresenter.jsx";
import HowToPlayPresenter from "./presenter/howToPlayPresenter.jsx";


const routes = [
  { path: "/", redirect: "/login" },
  { path: "/login", component: LoginPresenter },
  { path: "/home", component: HomepagePresenter },
  { path: "/profile", component: ProfilePresenter },
  { path: "/levels", component: LevelPresenter },
  { path: "/score", component: ScorePresenter },
  { path: "/difficulty/:levelId", component: DifficultyPresenter },
  { path: "/username", component: UsernamePresenter },
  { path: "/tutorials", component: TutorialPresenter },
  { path: "/tutorials/:tutorialId/difficulty", component: TutorialDifficultyPresenter },
  { path: "/color", component: ColorPickerPresenter },
  { path: "/how-to-play", component: HowToPlayPresenter },
];

export const router = createRouter({
  history: createWebHashHistory(),
  routes
});