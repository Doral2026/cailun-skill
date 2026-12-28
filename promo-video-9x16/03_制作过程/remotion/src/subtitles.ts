export interface SubtitleCue { id: number; start: number; end: number; startFrame: number; endFrame: number; text: string; }
export const SUBTITLES: SubtitleCue[] = [
  {
    "id": 1,
    "start": 0.1,
    "end": 1.5,
    "startFrame": 3,
    "endFrame": 45,
    "text": "你硬盘里是不是也存了"
  },
  {
    "id": 2,
    "start": 1.5,
    "end": 3.566,
    "startFrame": 45,
    "endFrame": 107,
    "text": "几十个小时的网课和线下录屏"
  },
  {
    "id": 3,
    "start": 3.666,
    "end": 5.333,
    "startFrame": 110,
    "endFrame": 160,
    "text": "买完从来没打开过"
  },
  {
    "id": 4,
    "start": 5.6,
    "end": 7.666,
    "startFrame": 168,
    "endFrame": 230,
    "text": "想直接把视频丢给AI总结"
  },
  {
    "id": 5,
    "start": 7.666,
    "end": 10.666,
    "startFrame": 230,
    "endFrame": 320,
    "text": "结果传了没几个Token额度直接被吸干"
  },
  {
    "id": 6,
    "start": 11.2,
    "end": 13.166,
    "startFrame": 336,
    "endFrame": 395,
    "text": "因为让大模型直接读视频"
  },
  {
    "id": 7,
    "start": 13.166,
    "end": 14.1,
    "startFrame": 395,
    "endFrame": 423,
    "text": "逐帧看画面"
  },
  {
    "id": 8,
    "start": 14.1,
    "end": 15.133,
    "startFrame": 423,
    "endFrame": 454,
    "text": "听长音频"
  },
  {
    "id": 9,
    "start": 15.166,
    "end": 17.766,
    "startFrame": 455,
    "endFrame": 533,
    "text": "是所有任务里最烧Token的"
  },
  {
    "id": 10,
    "start": 18.066,
    "end": 19.533,
    "startFrame": 542,
    "endFrame": 586,
    "text": "但真正费力的活"
  },
  {
    "id": 11,
    "start": 19.533,
    "end": 21.5,
    "startFrame": 586,
    "endFrame": 645,
    "text": "像语音转写抽画面"
  },
  {
    "id": 12,
    "start": 21.533,
    "end": 23.466,
    "startFrame": 646,
    "endFrame": 704,
    "text": "砍掉重复帧对齐时间轴"
  },
  {
    "id": 13,
    "start": 23.666,
    "end": 25.8,
    "startFrame": 710,
    "endFrame": 774,
    "text": "完全不用花大模型一分钱"
  },
  {
    "id": 14,
    "start": 25.933,
    "end": 28.466,
    "startFrame": 778,
    "endFrame": 854,
    "text": "直接挂在自己电脑本地就能跑完"
  },
  {
    "id": 15,
    "start": 28.933,
    "end": 31.866,
    "startFrame": 868,
    "endFrame": 956,
    "text": "所以我做了这个叫蔡伦的skill"
  },
  {
    "id": 16,
    "start": 32.333,
    "end": 34.866,
    "startFrame": 970,
    "endFrame": 1046,
    "text": "把装满课程视频的文件夹甩进去"
  },
  {
    "id": 17,
    "start": 34.966,
    "end": 36.7,
    "startFrame": 1049,
    "endFrame": 1101,
    "text": "它在本地先用高精度"
  },
  {
    "id": 18,
    "start": 36.7,
    "end": 38.366,
    "startFrame": 1101,
    "endFrame": 1151,
    "text": "语音模型转逐字稿"
  },
  {
    "id": 19,
    "start": 38.5,
    "end": 39.533,
    "startFrame": 1155,
    "endFrame": 1186,
    "text": "有现成字幕"
  },
  {
    "id": 20,
    "start": 39.533,
    "end": 41.3,
    "startFrame": 1186,
    "endFrame": 1239,
    "text": "还能0.1秒秒导"
  },
  {
    "id": 21,
    "start": 41.733,
    "end": 44.2,
    "startFrame": 1252,
    "endFrame": 1326,
    "text": "接着自动砍掉90%的静态废"
  },
  {
    "id": 22,
    "start": 44.2,
    "end": 45.966,
    "startFrame": 1326,
    "endFrame": 1379,
    "text": "画面和老师走动遮挡"
  },
  {
    "id": 23,
    "start": 46.1,
    "end": 49.0,
    "startFrame": 1383,
    "endFrame": 1470,
    "text": "只挑黑板或PPT真正变了的那几帧"
  },
  {
    "id": 24,
    "start": 49.3,
    "end": 52.133,
    "startFrame": 1479,
    "endFrame": 1564,
    "text": "最后才交给AI识字和提炼要点"
  },
  {
    "id": 25,
    "start": 52.766,
    "end": 54.133,
    "startFrame": 1583,
    "endFrame": 1624,
    "text": "以前只转语音"
  },
  {
    "id": 26,
    "start": 54.166,
    "end": 57.366,
    "startFrame": 1625,
    "endFrame": 1721,
    "text": "老师写在黑板和PPT上的公式框架全丢"
  },
  {
    "id": 27,
    "start": 57.7,
    "end": 60.266,
    "startFrame": 1731,
    "endFrame": 1808,
    "text": "现在蔡伦按时间中点把"
  },
  {
    "id": 28,
    "start": 60.266,
    "end": 63.0,
    "startFrame": 1808,
    "endFrame": 1890,
    "text": "画面原文高清原图和老师"
  },
  {
    "id": 29,
    "start": 63.0,
    "end": 65.766,
    "startFrame": 1890,
    "endFrame": 1973,
    "text": "逐字原话严丝合缝拼在一起"
  },
  {
    "id": 30,
    "start": 66.1,
    "end": 67.7,
    "startFrame": 1983,
    "endFrame": 2031,
    "text": "直接生成双击浏览器"
  },
  {
    "id": 31,
    "start": 67.7,
    "end": 70.366,
    "startFrame": 2031,
    "endFrame": 2111,
    "text": "就能打开的离线HTML电子书"
  },
  {
    "id": 32,
    "start": 70.7,
    "end": 72.666,
    "startFrame": 2121,
    "endFrame": 2180,
    "text": "点图能放大看小字"
  },
  {
    "id": 33,
    "start": 72.733,
    "end": 75.5,
    "startFrame": 2182,
    "endFrame": 2265,
    "text": "多集还能自动汇总全课总览"
  },
  {
    "id": 34,
    "start": 76.1,
    "end": 78.1,
    "startFrame": 2283,
    "endFrame": 2343,
    "text": "超过两集默认先拿最短"
  },
  {
    "id": 35,
    "start": 78.1,
    "end": 79.966,
    "startFrame": 2343,
    "endFrame": 2399,
    "text": "的一集跑样稿给你确认"
  },
  {
    "id": 36,
    "start": 80.066,
    "end": 81.533,
    "startFrame": 2402,
    "endFrame": 2446,
    "text": "不怕白等返工"
  },
  {
    "id": 37,
    "start": 81.966,
    "end": 84.1,
    "startFrame": 2459,
    "endFrame": 2523,
    "text": "不管是线下分享内部培训"
  },
  {
    "id": 38,
    "start": 84.1,
    "end": 85.966,
    "startFrame": 2523,
    "endFrame": 2579,
    "text": "还是考研考证的讲题录屏"
  },
  {
    "id": 39,
    "start": 86.0,
    "end": 88.9,
    "startFrame": 2580,
    "endFrame": 2667,
    "text": "切一下模式都能直接出逐题解析"
  },
  {
    "id": 40,
    "start": 89.7,
    "end": 92.366,
    "startFrame": 2691,
    "endFrame": 2771,
    "text": "古人把一车竹简压成几页纸"
  },
  {
    "id": 41,
    "start": 92.7,
    "end": 94.966,
    "startFrame": 2781,
    "endFrame": 2849,
    "text": "蔡伦把几十小时视频课"
  },
  {
    "id": 42,
    "start": 95.0,
    "end": 97.1,
    "startFrame": 2850,
    "endFrame": 2913,
    "text": "压成10分钟能读完的书"
  },
  {
    "id": 43,
    "start": 97.566,
    "end": 98.6,
    "startFrame": 2927,
    "endFrame": 2958,
    "text": "项目已经开源"
  },
  {
    "id": 44,
    "start": 98.666,
    "end": 100.566,
    "startFrame": 2960,
    "endFrame": 3017,
    "text": "搜 cailun-skill 就能找到"
  },
  {
    "id": 45,
    "start": 100.666,
    "end": 102.733,
    "startFrame": 3020,
    "endFrame": 3082,
    "text": "评论区扣「蔡伦」也发你"
  }
];
