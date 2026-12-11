import React from "react";
import { Composition } from "remotion";
import { PilotEpisode } from "./PilotEpisode";
import { PaperCollageDemo } from "./PaperCollageDemo";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Pilot16x9"
        component={PilotEpisode}
        durationInFrames={480}
        fps={30}
        width={1280}
        height={720}
        defaultProps={{ hasVoice: false }}
      />
      <Composition
        id="Pilot9x16"
        component={PilotEpisode}
        durationInFrames={480}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={{ hasVoice: false }}
      />
      <Composition
        id="PaperCollageDemo"
        component={PaperCollageDemo}
        durationInFrames={360}
        fps={30}
        width={1280}
        height={720}
      />
    </>
  );
};
