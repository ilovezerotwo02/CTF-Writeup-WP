using System;
using System.Collections;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;
using UnityEngine.SceneManagement;
using UnityEngine.Video;

namespace OldWorld
{
	// Token: 0x02000006 RID: 6
	public class GameController : MonoBehaviour
	{
		// Token: 0x06000043 RID: 67 RVA: 0x00004FEC File Offset: 0x000031EC
		private void Awake()
		{
			Application.targetFrameRate = 120;
			QualitySettings.vSyncCount = 0;
			int width = Screen.currentResolution.width;
			int height = Screen.currentResolution.height;
			int num = Mathf.Min(1600, width);
			int num2 = Mathf.Min(900, Mathf.Max(600, height - 80));
			Screen.SetResolution(num, num2, false);
		}

		// Token: 0x06000044 RID: 68 RVA: 0x00005050 File Offset: 0x00003250
		private void Start()
		{
			this.L = LevelLoader.Load();
			this.sessionNonce = Guid.NewGuid().ToString("N");
			this.hitFloors = new bool[this.L.floors.Length];
			if (this.L.floors2 != null && this.L.floors2.Length != 0)
			{
				this.hitFloors2 = new bool[this.L.floors2.Length];
			}
			this.LoadCover();
			this.white = Texture2D.whiteTexture;
			this.SetupFont();
			this.SetupCameras();
			this.SetupMaterials();
			this.SetupTrack();
			this.SetupPlanets();
			this.SetupVideo();
			base.StartCoroutine(this.LoadAudio());
		}

		// Token: 0x06000045 RID: 69 RVA: 0x00005110 File Offset: 0x00003310
		private void SetupFont()
		{
			this.font = Font.CreateDynamicFontFromOSFont(new string[] { "Microsoft YaHei", "Microsoft YaHei UI", "SimHei", "Arial" }, 24);
			if (this.font == null)
			{
				try
				{
					this.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
				}
				catch
				{
				}
			}
			this.stTitle = new GUIStyle();
			this.stTitle.font = this.font;
			this.stTitle.fontSize = 44;
			this.stTitle.fontStyle = 1;
			this.stTitle.alignment = 4;
			this.stTitle.normal.textColor = new Color(0.94f, 0.98f, 1f);
			this.stSub = new GUIStyle();
			this.stSub.font = this.font;
			this.stSub.fontSize = 18;
			this.stSub.alignment = 4;
			this.stSub.normal.textColor = new Color(0.62f, 0.8f, 0.9f);
			this.stSmall = new GUIStyle();
			this.stSmall.font = this.font;
			this.stSmall.fontSize = 14;
			this.stSmall.normal.textColor = new Color(0.72f, 0.8f, 0.88f);
			this.stText = new GUIStyle();
			this.stText.font = this.font;
			this.stText.fontSize = 18;
			this.stText.normal.textColor = new Color(0.9f, 0.95f, 1f);
			this.stHud = new GUIStyle();
			this.stHud.font = this.font;
			this.stHud.fontSize = 22;
			this.stHud.fontStyle = 1;
			this.stHud.normal.textColor = new Color(0.95f, 0.98f, 1f);
			this.stBig = new GUIStyle();
			this.stBig.font = this.font;
			this.stBig.fontSize = 72;
			this.stBig.fontStyle = 1;
			this.stBig.alignment = 4;
			this.stBig.normal.textColor = new Color(0.95f, 0.98f, 1f);
			this.stLabel = new GUIStyle();
			this.stLabel.font = this.font;
			this.stLabel.fontSize = 15;
			this.stLabel.normal.textColor = new Color(0.68f, 0.78f, 0.88f);
			this.stButton = new GUIStyle();
			this.stButton.font = this.font;
			this.stButton.fontSize = 22;
			this.stButton.fontStyle = 1;
			this.stButton.alignment = 4;
			this.stButton.normal.background = this.white;
			this.stButton.hover.background = this.white;
			this.stButton.active.background = this.white;
			this.stButton.normal.textColor = new Color(0.02f, 0.1f, 0.14f);
			this.stButton.hover.textColor = new Color(0.02f, 0.1f, 0.14f);
			this.stButton.active.textColor = new Color(0.02f, 0.1f, 0.14f);
			this.stHudR = new GUIStyle(this.stHud);
			this.stHudR.alignment = 5;
			this.stSmallR = new GUIStyle(this.stSmall);
			this.stSmallR.alignment = 5;
			this.stButtonText = new GUIStyle();
			this.stButtonText.font = this.font;
			this.stButtonText.fontSize = 22;
			this.stButtonText.fontStyle = 1;
			this.stButtonText.alignment = 4;
			this.stButtonText.normal.textColor = new Color(0.88f, 0.97f, 1f, 0.95f);
		}

		// Token: 0x06000046 RID: 70 RVA: 0x0000557C File Offset: 0x0000377C
		private void SetupCameras()
		{
			this.bgCam = new GameObject("BgCam").AddComponent<Camera>();
			this.bgCam.orthographic = true;
			this.bgCam.orthographicSize = 5f;
			this.bgCam.clearFlags = 2;
			this.bgCam.backgroundColor = new Color(0.015f, 0.02f, 0.04f);
			this.bgCam.depth = -10f;
			this.bgCam.cullingMask = 1073741824;
			this.bgCam.transform.position = Vector3.zero;
			GameObject gameObject = new GameObject("MainCam");
			gameObject.tag = "MainCamera";
			this.cam = gameObject.AddComponent<Camera>();
			gameObject.AddComponent<AudioListener>();
			this.cam.orthographic = true;
			this.cam.orthographicSize = 5f;
			this.cam.clearFlags = 3;
			this.cam.depth = 0f;
			this.cam.backgroundColor = Color.black;
			this.cam.cullingMask = -1073741825;
			this.cam.transform.position = new Vector3(0f, 0f, -10f);
		}

		// Token: 0x06000047 RID: 71 RVA: 0x000056C0 File Offset: 0x000038C0
		private void SetupMaterials()
		{
			this.glass = new Material(Shader.Find("OldWorld/TrackGlass"));
			this.glass.SetFloat("_Alpha", 0.55f);
			this.glass.SetFloat("_Glow", 0.65f);
			this.glass.SetFloat("_Seam", 0.2f);
			this.glowMat = new Material(Shader.Find("OldWorld/TrackGlow"));
			this.glowMat.SetFloat("_Intensity", 0.1f);
			this.shadowMat = new Material(Shader.Find("OldWorld/UnlitColor"));
			this.shadowMat.SetColor("_Color", new Color(0f, 0f, 0f, 0.24f));
		}

		// Token: 0x06000048 RID: 72 RVA: 0x0000578C File Offset: 0x0000398C
		private void SetupTrack()
		{
			Material material = new Material(Shader.Find("OldWorld/TileEdge"));
			material.SetColor("_Color", Color.white);
			material.SetFloat("_Intensity", 1.15f);
			this.track = TrackBuilder.Build(this.L, material);
			this.track.transform.SetParent(base.transform, false);
		}

		// Token: 0x06000049 RID: 73 RVA: 0x000057F4 File Offset: 0x000039F4
		private void SetupVideo()
		{
			this.video = base.gameObject.AddComponent<VideoPlayer>();
			this.video.playOnAwake = false;
			this.video.isLooping = false;
			this.video.audioOutputMode = 0;
			this.video.skipOnDrop = true;
			this.video.url = Path.Combine(Application.streamingAssetsPath, "video.mp4");
			this.video.renderMode = 2;
			this.videoRT = new RenderTexture(1280, 720, 0, 0);
			this.videoRT.Create();
			this.video.targetTexture = this.videoRT;
			this.video.prepareCompleted += delegate
			{
				this.videoReady = true;
				if (this.video != null)
				{
					this.video.frame = 0L;
				}
			};
			this.video.Prepare();
			this.blurRTa = new RenderTexture(1280, 720, 0, 0);
			this.blurRTb = new RenderTexture(1280, 720, 0, 0);
			this.blurRTa.Create();
			this.blurRTb.Create();
			this.blurMat = new Material(Shader.Find("OldWorld/VideoBlur"));
			this.blurMat.SetFloat("_BlurRadius", 5f);
			float num = this.bgCam.orthographicSize * 2f;
			float num2 = num * this.bgCam.aspect;
			GameObject gameObject = GameObject.CreatePrimitive(5);
			gameObject.name = "VideoQuad";
			gameObject.layer = 30;
			gameObject.transform.SetParent(this.bgCam.transform, false);
			gameObject.transform.localPosition = new Vector3(0f, 0f, 1f);
			gameObject.transform.localScale = new Vector3(num2, num, 1f);
			Material material = new Material(Shader.Find("OldWorld/SpriteAlpha"));
			material.mainTexture = this.blurRTb;
			material.SetColor("_Color", Color.white);
			gameObject.GetComponent<MeshRenderer>().sharedMaterial = material;
			GameObject gameObject2 = GameObject.CreatePrimitive(5);
			gameObject2.name = "VideoDark";
			gameObject2.layer = 30;
			gameObject2.transform.SetParent(this.bgCam.transform, false);
			gameObject2.transform.localPosition = new Vector3(0f, 0f, 0.9f);
			gameObject2.transform.localScale = new Vector3(num2, num, 1f);
			Material material2 = new Material(Shader.Find("OldWorld/UnlitColor"));
			material2.SetColor("_Color", new Color(0f, 0f, 0f, 0.3f));
			gameObject2.GetComponent<MeshRenderer>().sharedMaterial = material2;
			this.vignetteTex = this.MakeVignetteTexture();
			GameObject gameObject3 = GameObject.CreatePrimitive(5);
			gameObject3.name = "Vignette";
			gameObject3.layer = 30;
			gameObject3.transform.SetParent(this.bgCam.transform, false);
			gameObject3.transform.localPosition = new Vector3(0f, 0f, 0.8f);
			gameObject3.transform.localScale = new Vector3(num2, num, 1f);
			Material material3 = new Material(Shader.Find("OldWorld/SpriteAlpha"));
			material3.mainTexture = this.vignetteTex;
			material3.SetColor("_Color", Color.white);
			gameObject3.GetComponent<MeshRenderer>().sharedMaterial = material3;
		}

		// Token: 0x0600004A RID: 74 RVA: 0x00005B40 File Offset: 0x00003D40
		private void SetupPlanets()
		{
			this.texRed = this.MakePlanetTexture(new Color(1f, 0.28f, 0.22f), new Color(0.62f, 0.02f, 0.02f));
			this.texBlue = this.MakePlanetTexture(new Color(0.3f, 0.72f, 1f), new Color(0.02f, 0.22f, 0.62f));
			this.texPurple = this.MakePlanetTexture(new Color(0.8f, 0.42f, 1f), new Color(0.38f, 0.04f, 0.58f));
			this.glowTex = this.MakeGlowTexture();
			this.pA = this.MakePlanet("PlanetRed", this.texRed, new Color(1f, 0.3f, 0.24f), out this.gA, out this.tA, out this.rA);
			this.pB = this.MakePlanet("PlanetBlue", this.texBlue, new Color(0.3f, 0.72f, 1f), out this.gB, out this.tB, out this.rB);
			this.pC = this.MakePlanet("PlanetPurple", this.texPurple, new Color(0.8f, 0.42f, 1f), out this.gC, out this.tC, out this.rC);
			if (this.pC != null)
			{
				this.pC.gameObject.SetActive(false);
			}
		}

		// Token: 0x0600004B RID: 75 RVA: 0x00005CCC File Offset: 0x00003ECC
		private Transform MakePlanet(string name, Texture2D tex, Color color, out Transform glow, out TrailRenderer trail, out LineRenderer ring)
		{
			GameObject gameObject = new GameObject(name);
			gameObject.transform.SetParent(base.transform, false);
			gameObject.transform.position = new Vector3(0f, 0f, -0.2f);
			GameObject gameObject2 = GameObject.CreatePrimitive(5);
			gameObject2.name = "Body";
			gameObject2.transform.SetParent(gameObject.transform, false);
			gameObject2.transform.localScale = new Vector3(0.72f, 0.72f, 1f);
			Material material = new Material(Shader.Find("OldWorld/SpriteAlpha"));
			material.mainTexture = tex;
			material.SetColor("_Color", Color.white);
			gameObject2.GetComponent<MeshRenderer>().sharedMaterial = material;
			Object.Destroy(gameObject2.GetComponent<Collider>());
			GameObject gameObject3 = GameObject.CreatePrimitive(5);
			gameObject3.name = "Glow";
			gameObject3.transform.SetParent(gameObject.transform, false);
			gameObject3.transform.localPosition = new Vector3(0f, 0f, -0.01f);
			gameObject3.transform.localScale = new Vector3(1.95f, 1.95f, 1f);
			Material material2 = new Material(Shader.Find("OldWorld/SpriteAdditive"));
			material2.mainTexture = this.glowTex;
			material2.SetColor("_Color", new Color(color.r, color.g, color.b, 0.55f));
			gameObject3.GetComponent<MeshRenderer>().sharedMaterial = material2;
			Object.Destroy(gameObject3.GetComponent<Collider>());
			glow = gameObject3.transform;
			trail = gameObject.AddComponent<TrailRenderer>();
			Material material3 = new Material(Shader.Find("OldWorld/SpriteAdditive"));
			material3.mainTexture = this.glowTex;
			material3.SetColor("_Color", new Color(color.r, color.g, color.b, 0.6f));
			trail.material = material3;
			trail.time = 0.24f;
			trail.startWidth = 0.22f;
			trail.endWidth = 0f;
			trail.minVertexDistance = 0.015f;
			trail.numCapVertices = 6;
			trail.numCornerVertices = 6;
			trail.startColor = new Color(color.r, color.g, color.b, 0.55f);
			trail.endColor = new Color(color.r, color.g, color.b, 0f);
			GameObject gameObject4 = new GameObject("Ring");
			gameObject4.transform.SetParent(gameObject.transform, false);
			gameObject4.transform.localPosition = new Vector3(0f, 0f, -0.005f);
			ring = gameObject4.AddComponent<LineRenderer>();
			ring.useWorldSpace = false;
			ring.loop = true;
			ring.positionCount = 40;
			ring.startWidth = 0.014f;
			ring.endWidth = 0.014f;
			Material material4 = new Material(Shader.Find("OldWorld/SpriteAdditive"));
			material4.mainTexture = this.glowTex;
			material4.SetColor("_Color", new Color(color.r, color.g, color.b, 0.5f));
			ring.material = material4;
			ring.startColor = new Color(color.r, color.g, color.b, 0.45f);
			ring.endColor = new Color(color.r, color.g, color.b, 0.45f);
			for (int i = 0; i < 40; i++)
			{
				float num = (float)i * 3.1415927f * 2f / 40f;
				ring.SetPosition(i, new Vector3(Mathf.Sin(num) * 0.37f, Mathf.Cos(num) * 0.37f, 0f));
			}
			return gameObject.transform;
		}

		// Token: 0x0600004C RID: 76 RVA: 0x000060AF File Offset: 0x000042AF
		private IEnumerator LoadAudio()
		{
			string text = Path.Combine(Application.streamingAssetsPath, "song.ogg");
			string text2 = "file://" + text;
			using (UnityWebRequest req = UnityWebRequestMultimedia.GetAudioClip(text2, 14))
			{
				yield return req.SendWebRequest();
				if (req.result != 1)
				{
					Debug.LogError("audio load failed: " + req.error);
					yield break;
				}
				this.audio = base.gameObject.AddComponent<AudioSource>();
				this.audio.clip = DownloadHandlerAudioClip.GetContent(req);
				this.audio.playOnAwake = false;
				this.audio.loop = false;
				this.audio.volume = 1f;
				this.audio.spatialBlend = 0f;
				this.hitSource = base.gameObject.AddComponent<AudioSource>();
				this.hitSource.playOnAwake = false;
				this.hitSource.loop = false;
				this.hitSource.volume = 0.72f;
				this.hitSource.spatialBlend = 0f;
				string text3 = "file://" + Path.Combine(Application.streamingAssetsPath, "kick.wav");
				using (UnityWebRequest kr = UnityWebRequestMultimedia.GetAudioClip(text3, 20))
				{
					yield return kr.SendWebRequest();
					if (kr.result == 1)
					{
						this.hitClip = DownloadHandlerAudioClip.GetContent(kr);
					}
				}
				UnityWebRequest kr = null;
				this.loaded = true;
			}
			UnityWebRequest req = null;
			yield break;
			yield break;
		}

		// Token: 0x0600004D RID: 77 RVA: 0x000060C0 File Offset: 0x000042C0
		private void StartRun()
		{
			if (!this.loaded || this.started)
			{
				return;
			}
			this.started = true;
			this.started = true;
			this.countdown = true;
			this.countdownT = 180f / this.L.bpm;
			this.floorIndex = 0;
			this.t = 0f;
			this.ClearStaleArtifacts();
			if (this.video != null)
			{
				this.video.Prepare();
			}
		}

		// Token: 0x0600004E RID: 78 RVA: 0x0000613C File Offset: 0x0000433C
		private void BeginPlay()
		{
			this.countdown = false;
			this.playing = true;
			this.startWall = Time.time;
			if (this.audio != null)
			{
				this.audio.Play();
			}
			if (this.video != null)
			{
				this.video.Play();
			}
		}

		// Token: 0x0600004F RID: 79 RVA: 0x00006194 File Offset: 0x00004394
		private void Restart()
		{
			SceneManager.LoadScene(0);
		}

		// Token: 0x06000050 RID: 80 RVA: 0x0000619C File Offset: 0x0000439C
		private void CaptureShot()
		{
		}

		// Token: 0x06000051 RID: 81 RVA: 0x000061A0 File Offset: 0x000043A0
		private void LateUpdate()
		{
			if (this.blurMat == null || this.videoRT == null || this.blurRTa == null || this.blurRTb == null)
			{
				return;
			}
			if (this.video == null || !this.video.isPrepared)
			{
				return;
			}
			Graphics.Blit(this.videoRT, this.blurRTa, this.blurMat, 0);
			Graphics.Blit(this.blurRTa, this.blurRTb, this.blurMat, 1);
		}

		// Token: 0x06000052 RID: 82 RVA: 0x00006234 File Offset: 0x00004434
		private void Update()
		{
			if (!this.loaded)
			{
				return;
			}
			if (this.shotMode)
			{
				this.CaptureShot();
			}
			if (Input.GetKeyDown(292))
			{
				Screen.fullScreen = !Screen.fullScreen;
			}
			if (Input.GetKeyDown(27) && this.playing)
			{
				this.paused = !this.paused;
				if (this.audio != null)
				{
					if (this.paused)
					{
						this.audio.Pause();
					}
					else
					{
						this.audio.Play();
					}
				}
				if (this.video != null)
				{
					if (this.paused)
					{
						this.video.Pause();
					}
					else
					{
						this.video.Play();
					}
				}
			}
			if (this.paused)
			{
				if (Input.GetKeyDown(114))
				{
					this.Restart();
				}
				this.UpdateCamera(this.t, true);
				return;
			}
			if (!this.started)
			{
				this.introT += Time.deltaTime;
				if (this.introPhase == 1)
				{
					this.introOutT += Time.deltaTime;
					if (this.introOutT >= 0.35f)
					{
						this.StartRun();
						return;
					}
				}
				else if (Input.GetKeyDown(32) || Input.GetKeyDown(13) || Input.GetKeyDown(122) || Input.GetMouseButtonDown(0))
				{
					this.introPhase = 1;
				}
				this.UpdateCamera(0f, true);
				return;
			}
			if (this.countdown)
			{
				this.countdownT -= Time.deltaTime;
				this.UpdateCamera(0f, true);
				if (this.countdownT <= 0f)
				{
					this.BeginPlay();
				}
				return;
			}
			if (!this.playing)
			{
				if (Input.GetKeyDown(114))
				{
					this.Restart();
				}
				return;
			}
			if (this.failed || this.finished)
			{
				if (Input.GetKeyDown(114))
				{
					this.Restart();
				}
				return;
			}
			this.t = ((this.audio != null) ? (this.audio.time - this.L.offset - 0.025f) : 0f);
			if (this.t < 0f)
			{
				this.t = 0f;
			}
			int num = this.FloorAt(this.t);
			if (num != this.floorIndex)
			{
				this.floorIndex = num;
				this.activeA = !this.activeA;
				if (this.track != null)
				{
					this.track.SetActive(num);
				}
			}
			if (this.hitFloors2 != null)
			{
				int num2 = this.FloorAt2(this.t);
				if (num2 != this.floorIndex2)
				{
					this.floorIndex2 = num2;
					if (this.track != null)
					{
						this.track.SetActive2(num2);
					}
				}
			}
			if (this.Autoplay)
			{
				this.DoAutoplay();
				this.DoAutoplay2();
			}
			if (this.holdFloor >= 0 && this.t > this.holdUntil)
			{
				if (!Input.anyKey)
				{
					this.HoldBreak(this.holdFloor);
				}
				this.holdFloor = -1;
			}
			this.UpdateScene(this.t);
			this.UpdateScene2(this.t);
			bool flag = Input.GetKeyDown(32) || Input.GetKeyDown(13) || Input.GetKeyDown(122) || Input.GetMouseButtonDown(0);
			bool flag2 = Input.GetKeyDown(120) || Input.GetKeyDown(107);
			if (flag || flag2)
			{
				this.TryHit(flag, flag2);
			}
			if (this.overload > 0f)
			{
				this.overload = Mathf.Max(0f, this.overload - Time.deltaTime * 1.6f);
			}
			this.CheckMiss();
			this.CheckMiss2();
			int num3 = this.L.floors.Length - 1;
			if (!this.finished && !this.failed && this.t >= this.FloorEnd(num3) + 0.2f && !this.hitFloors[num3])
			{
				this.MissFloor(num3);
			}
			if (this.pendingWin && !this.finished && !this.failed && this.audio != null && this.audio.time >= this.L.audioSeconds - 0.35f)
			{
				this.pendingWin = false;
				this.Win();
			}
		}

		// Token: 0x06000053 RID: 83 RVA: 0x00006654 File Offset: 0x00004854
		private int FloorAt(float time)
		{
			int num = 0;
			int num2 = 0;
			while (num2 < this.L.floors.Length && this.L.floors[num2].t <= time + 0.0001f)
			{
				num = num2;
				num2++;
			}
			return num;
		}

		// Token: 0x1700000F RID: 15
		// (get) Token: 0x06000054 RID: 84 RVA: 0x0000669C File Offset: 0x0000489C
		private int TotalFloors
		{
			get
			{
				int num = 0;
				for (int i = 0; i < this.L.floors.Length; i++)
				{
					if (this.L.floors[i].spin == 0)
					{
						num++;
					}
				}
				return num + ((this.L.floors2 != null) ? this.L.floors2.Length : 0);
			}
		}

		// Token: 0x06000055 RID: 85 RVA: 0x000066FC File Offset: 0x000048FC
		private int FloorAt2(float time)
		{
			if (this.L.floors2 == null || this.L.floors2.Length == 0)
			{
				return -1;
			}
			int num = 0;
			int num2 = 0;
			while (num2 < this.L.floors2.Length && this.L.floors2[num2].t <= time + 0.0001f)
			{
				num = num2;
				num2++;
			}
			return num;
		}

		// Token: 0x06000056 RID: 86 RVA: 0x00006760 File Offset: 0x00004960
		private float FloorEnd2(int i)
		{
			if (this.L.floors2 == null || i < 0 || i >= this.L.floors2.Length)
			{
				return this.t;
			}
			if (i + 1 < this.L.floors2.Length)
			{
				return this.L.floors2[i + 1].t;
			}
			return Mathf.Max(this.L.lastTime, this.L.floors2[i].t + 0.5f);
		}

		// Token: 0x06000057 RID: 87 RVA: 0x000067E4 File Offset: 0x000049E4
		private float FloorEnd(int i)
		{
			if (i + 1 < this.L.floors.Length)
			{
				return this.L.floors[i + 1].t;
			}
			return Mathf.Max(this.L.lastTime, this.L.floors[i].t + 0.5f);
		}

		// Token: 0x06000058 RID: 88 RVA: 0x00006840 File Offset: 0x00004A40
		private float AngleAt(int i, float time)
		{
			FloorData floorData = this.L.floors[i];
			float num = this.FloorEnd(i);
			float num2 = Mathf.Clamp01((time - floorData.t) / Mathf.Max(0.0001f, num - floorData.t));
			if (floorData.delay > 0f)
			{
				float num3 = floorData.delay * (60f / this.L.bpm);
				num2 = Mathf.Clamp01((time - floorData.t - num3) / Mathf.Max(0.0001f, num - floorData.t - num3));
			}
			return floorData.entry + ((floorData.spin != 0) ? floorData.sweep : LevelLoader.ShortSweep(floorData)) * num2;
		}

		// Token: 0x06000059 RID: 89 RVA: 0x000068F0 File Offset: 0x00004AF0
		private void UpdateScene(float time)
		{
			this.floorIndex = Mathf.Clamp(this.floorIndex, 0, this.L.floors.Length - 1);
			FloorData floorData = this.L.floors[this.floorIndex];
			float num = this.FloorEnd(this.floorIndex);
			float num2 = Mathf.Clamp01((time - floorData.t) / Mathf.Max(0.0001f, num - floorData.t));
			if (floorData.delay > 0f)
			{
				float num3 = floorData.delay * (60f / this.L.bpm);
				num2 = Mathf.Clamp01((time - floorData.t - num3) / Mathf.Max(0.0001f, num - floorData.t - num3));
			}
			float num4 = LevelLoader.ShortSweep(floorData);
			float num5 = floorData.entry + ((floorData.spin != 0) ? floorData.sweep : num4) * num2;
			Vector3 vector;
			vector..ctor(floorData.x, floorData.y, 0f);
			Vector3 vector2;
			vector2..ctor(Mathf.Sin(num5), Mathf.Cos(num5), 0f);
			Transform transform = (this.activeA ? this.pA : this.pB);
			Transform transform2 = (this.activeA ? this.pB : this.pA);
			if (transform != null)
			{
				if (floorData.spin != 0)
				{
					transform.position = vector + new Vector3(0f, 0f, -0.2f);
				}
				else
				{
					transform.position = vector + vector2 * 1.02f + new Vector3(0f, 0f, -0.2f);
				}
			}
			if (transform2 != null)
			{
				transform2.position = vector + new Vector3(0f, 0f, -0.2f);
			}
			LineRenderer lineRenderer = (this.activeA ? this.rA : this.rB);
			if (lineRenderer != null)
			{
				float num6 = 1f;
				if (this.holdFloor >= 0 && this.holdFloor < this.L.floors.Length && this.holdFloor == this.floorIndex)
				{
					float num7 = this.holdUntil - this.FloorEnd(this.holdFloor);
					if (num7 > 0.0001f)
					{
						float num8 = Mathf.Clamp01((time - this.FloorEnd(this.holdFloor)) / num7);
						num6 = 1f + 0.75f * num8;
					}
				}
				lineRenderer.transform.localScale = new Vector3(num6, num6, 1f);
			}
			if (this.pC != null)
			{
				bool flag = floorData.pseudo != 0 && !this.hitFloors[this.floorIndex];
				if (this.pC.gameObject.activeSelf != flag)
				{
					this.pC.gameObject.SetActive(flag);
				}
				if (flag)
				{
					Vector3 vector3;
					vector3..ctor(Mathf.Sin(num5 + 3.1415927f), Mathf.Cos(num5 + 3.1415927f), 0f);
					this.pC.position = vector + vector3 * 1.02f + new Vector3(0f, 0f, -0.2f);
				}
			}
			this.UpdateCamera(time, false);
		}

		// Token: 0x0600005A RID: 90 RVA: 0x00006C3C File Offset: 0x00004E3C
		private void UpdateScene2(float time)
		{
			if (this.pC == null || this.L.floors2 == null || this.L.floors2.Length == 0)
			{
				return;
			}
			int num = Mathf.Clamp(this.floorIndex2, 0, this.L.floors2.Length - 1);
			FloorData floorData = this.L.floors2[num];
			float num2 = this.FloorEnd2(num);
			float num3 = Mathf.Clamp01((time - floorData.t) / Mathf.Max(0.0001f, num2 - floorData.t));
			float num4 = floorData.entry + LevelLoader.ShortSweep(floorData) * num3;
			Vector3 vector;
			vector..ctor(floorData.x, floorData.y, 0f);
			Vector3 vector2;
			vector2..ctor(Mathf.Sin(num4), Mathf.Cos(num4), 0f);
			bool flag = time >= floorData.t - 0.05f && !this.hitFloors2[num] && time < num2 + 0.4f;
			if (this.pC.gameObject.activeSelf != flag)
			{
				this.pC.gameObject.SetActive(flag);
			}
			if (flag)
			{
				this.pC.position = vector + vector2 * 1.02f + new Vector3(0f, 0f, -0.2f);
			}
		}

		// Token: 0x0600005B RID: 91 RVA: 0x00006D92 File Offset: 0x00004F92
		private void DoAutoplay()
		{
		}

		// Token: 0x0600005C RID: 92 RVA: 0x00006D94 File Offset: 0x00004F94
		private float AngleDiff(int j, float time, float sweeps)
		{
			FloorData floorData = this.L.floors[j];
			float num = this.FloorEnd(j);
			float num2 = (time - floorData.t) / Mathf.Max(0.0001f, num - floorData.t);
			return Mathf.DeltaAngle((floorData.entry + sweeps * num2) * 57.29578f, (floorData.entry + sweeps) * 57.29578f);
		}

		// Token: 0x0600005D RID: 93 RVA: 0x00006DF8 File Offset: 0x00004FF8
		private void TryHit(bool primary, bool secondary)
		{
			int num = this.L.floors.Length - 1;
			float num2 = 99f;
			int num3 = -1;
			for (int i = Mathf.Max(0, this.floorIndex - 1); i <= Mathf.Min(this.floorIndex, num); i++)
			{
				if (!this.hitFloors[i] && this.L.floors[i].spin == 0)
				{
					float num4 = this.t - this.FloorEnd(i);
					if (Mathf.Abs(num4) < Mathf.Abs(num2))
					{
						num2 = num4;
						num3 = i;
					}
				}
			}
			int num5 = -1;
			float num6 = 99f;
			if (this.hitFloors2 != null && this.L.floors2 != null)
			{
				int num7 = this.L.floors2.Length - 1;
				for (int j = Mathf.Max(0, this.floorIndex2 - 1); j <= Mathf.Min(this.floorIndex2, num7); j++)
				{
					if (j >= 0 && !this.hitFloors2[j])
					{
						float num8 = this.t - this.FloorEnd2(j);
						if (Mathf.Abs(num8) < Mathf.Abs(num6))
						{
							num6 = num8;
							num5 = j;
						}
					}
				}
			}
			bool flag = num5 >= 0 && (num3 < 0 || Mathf.Abs(num6) < Mathf.Abs(num2));
			int num9 = (flag ? num5 : num3);
			float num10 = (flag ? num6 : num2);
			float num11 = this.HitWindow(num9);
			if (num9 < 0 || Mathf.Abs(num10) > num11)
			{
				if (num10 < 0f)
				{
					this.cTe++;
					this.ShowHit("TOO EARLY", 0f, new Color(1f, 0.32f, 0.32f));
				}
				else
				{
					this.cTl++;
					this.ShowHit("TOO LATE", 0f, new Color(1f, 0.4f, 0.4f));
				}
				this.overload += 0.45f;
				if (this.overload > 1.35f)
				{
					int num12 = this.floorIndex;
					if (num12 < this.hitFloors.Length && !this.hitFloors[num12])
					{
						this.MissFloor(num12);
					}
				}
				return;
			}
			if (!flag && this.L.floors[num9].pseudo != 0)
			{
				if (this.pseudoFloor != num9)
				{
					this.pseudoFloor = num9;
					this.pseudoMask = 0;
				}
				if (primary)
				{
					this.pseudoMask |= 1;
				}
				if (secondary)
				{
					this.pseudoMask |= 2;
				}
				if (this.pseudoMask != 3)
				{
					int num13 = (((this.pseudoMask & 1) != 0) ? 1 : 0) + (((this.pseudoMask & 2) != 0) ? 1 : 0);
					this.ShowHit(string.Format("PSEUDO {0}/2", num13), 0f, new Color(0.8f, 0.42f, 1f));
					return;
				}
			}
			float num14 = Mathf.Abs(num10);
			string text = ((num14 <= 0.05f) ? "PERFECT" : ((num14 <= 0.095f) ? "GREAT" : "GOOD"));
			if (flag)
			{
				this.HitFloor2(num9, num10, text);
				return;
			}
			if (this.L.floors[num9].hold > 0f)
			{
				this.HitFloor(num9, num10, text);
				this.holdFloor = num9;
				this.holdUntil = this.FloorEnd(num9) + this.L.floors[num9].hold * (60f / this.L.bpm);
				this.ShowHit("HOLD!", 0f, new Color(0.55f, 0.95f, 1f));
				return;
			}
			this.HitFloor(num9, num10, text);
		}

		// Token: 0x0600005E RID: 94 RVA: 0x000071AC File Offset: 0x000053AC
		private float HitWindow(int j)
		{
			int num = ((j >= 0 && j < this.L.floors.Length) ? this.L.floors[j].sec : 0);
			return this.HitWindowSec(num);
		}

		// Token: 0x0600005F RID: 95 RVA: 0x000071EC File Offset: 0x000053EC
		private float HitWindowSec(int sec)
		{
			float[] array = new float[] { 1f, 1f, 0.8f, 0.8f, 0.6f, 0.6f, 0.6f, 0.5f, 0.45f };
			return 60f / this.L.bpm / 3f * array[Mathf.Clamp(sec, 0, 8)];
		}

		// Token: 0x06000060 RID: 96 RVA: 0x00007230 File Offset: 0x00005430
		private void CheckMiss()
		{
			int num = this.L.floors.Length - 1;
			for (int i = Mathf.Max(0, this.floorIndex - 1); i <= Mathf.Min(this.floorIndex, num); i++)
			{
				if (!this.hitFloors[i] && this.L.floors[i].spin == 0 && this.t > this.FloorEnd(i) + this.HitWindow(i) + 0.04f)
				{
					this.MissFloor(i);
					if (this.failed)
					{
						return;
					}
				}
			}
		}

		// Token: 0x06000061 RID: 97 RVA: 0x000072BC File Offset: 0x000054BC
		private void HoldBreak(int i)
		{
			if (this.failed || this.finished)
			{
				return;
			}
			this.combo = 0;
			this.cFm++;
			this.ShowHit("HOLD BREAK", 0f, new Color(1f, 0.35f, 0.35f));
			if (this.NoFail)
			{
				this.overload = 0f;
				return;
			}
			this.deaths++;
			this.failed = true;
			this.playing = false;
			if (this.audio != null)
			{
				this.audio.Pause();
			}
			if (this.video != null)
			{
				this.video.Pause();
			}
		}

		// Token: 0x06000062 RID: 98 RVA: 0x00007378 File Offset: 0x00005578
		private void HitFloor(int i, float diff, string grade)
		{
			if (this.hitFloors[i])
			{
				return;
			}
			this.hitFloors[i] = true;
			this.pseudoFloor = -1;
			this.pseudoMask = 0;
			this.validHits++;
			this.combo++;
			if (this.combo > this.bestCombo)
			{
				this.bestCombo = this.combo;
			}
			this.lastHitFloor = i;
			this.overload = 0f;
			if (this.hitSource != null && this.hitClip != null)
			{
				this.hitSource.PlayOneShot(this.hitClip, 0.72f);
			}
			int num = Mathf.RoundToInt(Mathf.Abs(diff) * 1000f);
			if (grade == "PERFECT")
			{
				if (num <= 50)
				{
					this.cX++;
				}
				else if (num <= 95)
				{
					this.cPm++;
				}
				else
				{
					this.cPp++;
				}
			}
			else if (grade == "GREAT")
			{
				this.cEp++;
			}
			else
			{
				this.cLp++;
			}
			this.runLog.Append('1').Append(i).Append(':')
				.Append(grade)
				.Append(':')
				.Append(num)
				.Append(';');
			this.ShowHit(grade, diff, new Color(0.55f, 0.95f, 1f));
			this.Pulse(i);
			if (i >= this.L.floors.Length - 1)
			{
				this.pendingWin = true;
			}
		}

		// Token: 0x06000063 RID: 99 RVA: 0x00007518 File Offset: 0x00005718
		private void HitFloor2(int i, float diff, string grade)
		{
			if (this.hitFloors2 == null || i < 0 || i >= this.hitFloors2.Length)
			{
				return;
			}
			if (this.hitFloors2[i])
			{
				return;
			}
			this.hitFloors2[i] = true;
			this.validHits++;
			this.combo++;
			if (this.combo > this.bestCombo)
			{
				this.bestCombo = this.combo;
			}
			this.overload = 0f;
			if (this.hitSource != null && this.hitClip != null)
			{
				this.hitSource.PlayOneShot(this.hitClip, 0.72f);
			}
			int num = Mathf.RoundToInt(Mathf.Abs(diff) * 1000f);
			if (grade == "PERFECT")
			{
				if (num <= 50)
				{
					this.cX++;
				}
				else if (num <= 95)
				{
					this.cPm++;
				}
				else
				{
					this.cPp++;
				}
			}
			else if (grade == "GREAT")
			{
				this.cEp++;
			}
			else
			{
				this.cLp++;
			}
			this.runLog.Append('2').Append(i).Append(':')
				.Append(grade)
				.Append(':')
				.Append(num)
				.Append(';');
			this.ShowHit(grade, diff, new Color(0.8f, 0.42f, 1f));
		}

		// Token: 0x06000064 RID: 100 RVA: 0x0000769C File Offset: 0x0000589C
		private void MissFloor2(int i)
		{
			if (this.failed || this.finished)
			{
				return;
			}
			this.combo = 0;
			this.cFm++;
			this.ShowHit("MISS", 0f, new Color(1f, 0.35f, 0.35f));
			if (this.NoFail)
			{
				this.overload = 0f;
				return;
			}
			this.deaths++;
			this.failed = true;
			this.playing = false;
			if (this.audio != null)
			{
				this.audio.Pause();
			}
			if (this.video != null)
			{
				this.video.Pause();
			}
		}

		// Token: 0x06000065 RID: 101 RVA: 0x00007758 File Offset: 0x00005958
		private void CheckMiss2()
		{
			if (this.hitFloors2 == null || this.L.floors2 == null)
			{
				return;
			}
			int num = this.L.floors2.Length - 1;
			for (int i = Mathf.Max(0, this.floorIndex2 - 1); i <= Mathf.Min(this.floorIndex2, num); i++)
			{
				if (i >= 0 && !this.hitFloors2[i] && this.L.floors2[i].t <= this.t && this.t > this.FloorEnd2(i) + this.HitWindowSec(this.L.floors2[i].sec) + 0.04f)
				{
					this.MissFloor2(i);
					if (this.failed)
					{
						return;
					}
				}
			}
		}

		// Token: 0x06000066 RID: 102 RVA: 0x00007815 File Offset: 0x00005A15
		private void DoAutoplay2()
		{
		}

		// Token: 0x06000067 RID: 103 RVA: 0x00007818 File Offset: 0x00005A18
		private void MissFloor(int i)
		{
			if (this.failed || this.finished)
			{
				return;
			}
			this.combo = 0;
			this.cFm++;
			this.ShowHit("MISS", 0f, new Color(1f, 0.35f, 0.35f));
			if (this.NoFail)
			{
				this.overload = 0f;
				return;
			}
			this.failed = true;
			this.playing = false;
			if (this.audio != null)
			{
				this.audio.Pause();
			}
			if (this.video != null)
			{
				this.video.Pause();
			}
		}

		// Token: 0x06000068 RID: 104 RVA: 0x000078C4 File Offset: 0x00005AC4
		private void Win()
		{
			if (this.finished || this.failed)
			{
				return;
			}
			if (!this.AllMainHit())
			{
				this.resultNote = "档案残缺：仍有未回响的格子";
				this.failed = true;
				this.playing = false;
				if (this.audio != null)
				{
					this.audio.Pause();
				}
				if (this.video != null)
				{
					this.video.Pause();
				}
				return;
			}
			this.finished = true;
			this.playing = false;
			this.ComputeResult();
		}

		// Token: 0x06000069 RID: 105 RVA: 0x0000794C File Offset: 0x00005B4C
		private bool AllMainHit()
		{
			if (this.hitFloors == null)
			{
				return false;
			}
			for (int i = 0; i < this.hitFloors.Length; i++)
			{
				if (this.L.floors[i].spin == 0 && !this.hitFloors[i])
				{
					return false;
				}
			}
			return true;
		}

		// Token: 0x0600006A RID: 106 RVA: 0x00007997 File Offset: 0x00005B97
		private void ShowHit(string text, float ms, Color color)
		{
			this.hitText = text;
			this.hitTextT = Time.time;
			this.hitColor = color;
		}

		// Token: 0x0600006B RID: 107 RVA: 0x000079B4 File Offset: 0x00005BB4
		private void Pulse(int i)
		{
			if (this.gA == null || this.gB == null)
			{
				return;
			}
			Transform transform = ((i % 2 == 0) ? this.gA : this.gB);
			base.StartCoroutine(this.PulseCo(transform));
		}

		// Token: 0x0600006C RID: 108 RVA: 0x00007A00 File Offset: 0x00005C00
		private IEnumerator PulseCo(Transform g)
		{
			float d = 0.28f;
			float e = 0f;
			Vector3 baseScale = new Vector3(1.55f, 1.55f, 1f);
			while (e < d)
			{
				e += Time.deltaTime;
				float num = e / d;
				g.localScale = baseScale * (1f + 0.6f * num);
				yield return null;
			}
			g.localScale = baseScale;
			yield break;
		}

		// Token: 0x0600006D RID: 109 RVA: 0x00007A10 File Offset: 0x00005C10
		private CameraData CamEvent(float time)
		{
			CameraData cameraData = null;
			int num = 0;
			while (num < this.L.cameras.Length && this.L.cameras[num].t <= time + 0.0001f)
			{
				cameraData = this.L.cameras[num];
				num++;
			}
			return cameraData;
		}

		// Token: 0x0600006E RID: 110 RVA: 0x00007A64 File Offset: 0x00005C64
		private CameraData CamPrev(float time)
		{
			CameraData cameraData = null;
			CameraData cameraData2 = null;
			int num = 0;
			while (num < this.L.cameras.Length && this.L.cameras[num].t <= time + 0.0001f)
			{
				cameraData2 = cameraData;
				cameraData = this.L.cameras[num];
				num++;
			}
			return cameraData2;
		}

		// Token: 0x0600006F RID: 111 RVA: 0x00007ABC File Offset: 0x00005CBC
		private void UpdateCamera(float time, bool instant)
		{
			int num = Mathf.Clamp(this.floorIndex, 0, this.L.floors.Length - 1);
			FloorData floorData = this.L.floors[num];
			CameraData cameraData = this.CamEvent(time);
			CameraData cameraData2 = this.CamPrev(time);
			float num2 = 100f;
			float num3 = 0f;
			float num4 = 0f;
			float num5 = 0f;
			if (cameraData != null)
			{
				float num6 = 1f;
				if (cameraData2 != null && cameraData.dur > 0.0001f)
				{
					num6 = Mathf.Clamp01((time - cameraData.t) / cameraData.dur);
				}
				num6 = this.Ease(cameraData.ease, num6);
				num2 = Mathf.Lerp((cameraData2 != null) ? cameraData2.zoom : cameraData.zoom, cameraData.zoom, num6);
				num3 = Mathf.Lerp((cameraData2 != null) ? cameraData2.x : cameraData.x, cameraData.x, num6);
				num4 = Mathf.Lerp((cameraData2 != null) ? cameraData2.y : cameraData.y, cameraData.y, num6);
				num5 = Mathf.Lerp((cameraData2 != null) ? cameraData2.rot : cameraData.rot, cameraData.rot, num6);
			}
			Vector3 vector;
			vector..ctor(floorData.x + num3, floorData.y + num4, -10f);
			Transform transform = (this.activeA ? this.pA : this.pB);
			if (transform != null)
			{
				float num7 = LevelLoader.ShortSweep(floorData);
				float num8 = floorData.entry + num7 * Mathf.Clamp01((time - floorData.t) / Mathf.Max(0.0001f, this.FloorEnd(this.floorIndex) - floorData.t));
				Vector3 vector2 = new Vector3(Mathf.Sin(num8), Mathf.Cos(num8), 0f) * 0.45f;
				vector..ctor(transform.position.x + vector2.x + num3, transform.position.y + vector2.y + num4, -10f);
			}
			if (instant)
			{
				this.cam.transform.position = vector;
				this.cam.orthographicSize = 4.2f * num2 / 100f;
				this.cam.transform.rotation = Quaternion.Euler(0f, 0f, num5);
				return;
			}
			float num9 = 1f - Mathf.Exp(-Time.deltaTime / 0.1f);
			this.cam.transform.position = Vector3.Lerp(this.cam.transform.position, vector, num9);
			this.cam.orthographicSize = Mathf.Lerp(this.cam.orthographicSize, 4.2f * num2 / 100f, num9);
			float num10 = Mathf.LerpAngle(this.cam.transform.rotation.eulerAngles.z, num5, num9);
			this.cam.transform.rotation = Quaternion.Euler(0f, 0f, num10);
		}

		// Token: 0x06000070 RID: 112 RVA: 0x00007DCC File Offset: 0x00005FCC
		private float Ease(string name, float x)
		{
			x = Mathf.Clamp01(x);
			if (name == "InSine")
			{
				return 1f - Mathf.Cos(x * 3.1415927f * 0.5f);
			}
			if (name == "OutSine")
			{
				return Mathf.Sin(x * 3.1415927f * 0.5f);
			}
			if (name == "InOutSine")
			{
				return -(Mathf.Cos(3.1415927f * x) - 1f) * 0.5f;
			}
			if (name == "OutQuad")
			{
				return 1f - (1f - x) * (1f - x);
			}
			if (!(name == "InOutQuad"))
			{
				return x;
			}
			if (x >= 0.5f)
			{
				return 1f - Mathf.Pow(-2f * x + 2f, 2f) * 0.5f;
			}
			return 2f * x * x;
		}

		// Token: 0x06000071 RID: 113 RVA: 0x00007EBC File Offset: 0x000060BC
		private void ComputeResult()
		{
			string text = string.Join("", this.L.colors);
			if (text.Length < 6 || text.Length % 6 != 0)
			{
				this.resultNote = "谱面档案不完整";
				return;
			}
			if (this.autoplayUsed && !this.forceValid)
			{
				this.resultNote = "回声失真：自动演奏被拒绝";
				return;
			}
			if (this.validHits <= 0 && !this.forceValid)
			{
				this.resultNote = "回声失真：未检测到有效击打";
				return;
			}
			this.echoCode = GameController.ComputeEcho(text, this.RunDigest());
			this.flagText = GameController.FlagPlain();
			this.perfectEcho = this.validHits == this.TotalFloors && this.cEp == 0 && this.cLp == 0 && this.cFm == 0 && this.deaths == 0 && this.cX + this.cPm + this.cPp == this.validHits;
			this.WriteArchive(text);
			this.WriteResult(text);
		}

		// Token: 0x06000072 RID: 114 RVA: 0x00007FB8 File Offset: 0x000061B8
		private static string ComputeEcho(string colors, string runDigest)
		{
			string text;
			using (HMACSHA256 hmacsha = new HMACSHA256(GameController.GetSecret()))
			{
				byte[] array = hmacsha.ComputeHash(Encoding.UTF8.GetBytes("ECHO|" + colors + "|" + runDigest));
				StringBuilder stringBuilder = new StringBuilder(16);
				for (int i = 0; i < 8; i++)
				{
					stringBuilder.Append(array[i].ToString("X2"));
				}
				text = stringBuilder.ToString();
			}
			return text;
		}

		// Token: 0x06000073 RID: 115 RVA: 0x00008044 File Offset: 0x00006244
		private string RunDigest()
		{
			string text3;
			using (SHA256 sha = SHA256.Create())
			{
				HashAlgorithm hashAlgorithm = sha;
				Encoding utf = Encoding.UTF8;
				string text = this.sessionNonce;
				string text2 = "|";
				StringBuilder stringBuilder = this.runLog;
				byte[] array = hashAlgorithm.ComputeHash(utf.GetBytes(text + text2 + ((stringBuilder != null) ? stringBuilder.ToString() : null)));
				StringBuilder stringBuilder2 = new StringBuilder(64);
				for (int i = 0; i < array.Length; i++)
				{
					stringBuilder2.Append(array[i].ToString("x2"));
				}
				text3 = stringBuilder2.ToString();
			}
			return text3;
		}

		// Token: 0x06000074 RID: 116 RVA: 0x000080E0 File Offset: 0x000062E0
		private static byte[] GetSecret()
		{
			byte[] array = new byte[GameController.EchoSeed.Length];
			for (int i = 0; i < array.Length; i++)
			{
				array[i] = GameController.EchoSeed[i] ^ (byte)(91 + i * 29);
			}
			return array;
		}

		// Token: 0x06000075 RID: 117 RVA: 0x00008120 File Offset: 0x00006320
		private static string FlagPlain()
		{
			string text;
			try
			{
				byte[] secret = GameController.GetSecret();
				byte[] array = new byte[GameController.FlagBlob.Length];
				for (int i = 0; i < GameController.FlagBlob.Length; i++)
				{
					array[i] = (byte)((int)(GameController.FlagBlob[i] ^ secret[i % secret.Length]) ^ ((i * 7 + 3) & 255));
				}
				text = Encoding.UTF8.GetString(array);
			}
			catch
			{
				text = "";
			}
			return text;
		}

		// Token: 0x06000076 RID: 118 RVA: 0x0000819C File Offset: 0x0000639C
		private void WriteArchive(string colors)
		{
			try
			{
				byte[] array;
				using (SHA256 sha = SHA256.Create())
				{
					array = sha.ComputeHash(Encoding.UTF8.GetBytes(colors + "|" + this.echoCode));
				}
				byte[] bytes = Encoding.UTF8.GetBytes(GameController.FlagPlain());
				byte[] array2 = new byte[16];
				byte[] bytes2 = Encoding.UTF8.GetBytes(this.sessionNonce + "|iv");
				using (SHA256 sha2 = SHA256.Create())
				{
					Array.Copy(sha2.ComputeHash(bytes2), 0, array2, 0, 16);
				}
				byte[] array3;
				using (Aes aes = Aes.Create())
				{
					aes.KeySize = 256;
					aes.Mode = 1;
					aes.Padding = 2;
					aes.Key = array;
					aes.IV = array2;
					using (ICryptoTransform cryptoTransform = aes.CreateEncryptor())
					{
						array3 = cryptoTransform.TransformFinalBlock(bytes, 0, bytes.Length);
					}
				}
				byte[] bytes3 = Encoding.ASCII.GetBytes(this.echoCode);
				using (FileStream fileStream = new FileStream(Path.Combine(GameController.ArtifactDir(), "档案.flag"), 2, 2))
				{
					fileStream.Write(GameController.ArchiveMagic, 0, GameController.ArchiveMagic.Length);
					fileStream.Write(bytes3, 0, bytes3.Length);
					fileStream.Write(array2, 0, array2.Length);
					fileStream.Write(array3, 0, array3.Length);
				}
			}
			catch
			{
			}
		}

		// Token: 0x06000077 RID: 119 RVA: 0x000083B0 File Offset: 0x000065B0
		private static string ArtifactDir()
		{
			return Directory.GetParent(Application.dataPath).FullName;
		}

		// Token: 0x06000078 RID: 120 RVA: 0x000083C4 File Offset: 0x000065C4
		private void ClearStaleArtifacts()
		{
			try
			{
				string text = GameController.ArtifactDir();
				foreach (string text2 in new string[] { "档案.flag", "回响.txt" })
				{
					try
					{
						string text3 = Path.Combine(text, text2);
						if (File.Exists(text3))
						{
							File.Delete(text3);
						}
					}
					catch
					{
					}
				}
			}
			catch
			{
			}
		}

		// Token: 0x06000079 RID: 121 RVA: 0x00008440 File Offset: 0x00006640
		private void WriteResult(string colors)
		{
			try
			{
				string text = GameController.ArtifactDir();
				StringBuilder stringBuilder = new StringBuilder();
				stringBuilder.AppendLine("旧世新生 · 结算回响");
				stringBuilder.AppendLine("回响码: " + GameController.FormatEcho(this.echoCode));
				stringBuilder.AppendLine("有效击打: " + this.validHits.ToString() + " / " + this.TotalFloors.ToString());
				stringBuilder.AppendLine("完美回响: " + (this.perfectEcho ? "是（全程 PERFECT）" : "否"));
				stringBuilder.AppendLine("自动演奏: " + (this.autoplayUsed ? "是" : "否"));
				stringBuilder.AppendLine();
				stringBuilder.AppendLine("颜色串（按出现顺序）:");
				stringBuilder.AppendLine(colors);
				stringBuilder.AppendLine();
				stringBuilder.AppendLine("提示: 颜色串 + \"|\" + 回响码 的 SHA-256 是档案密钥。");
				stringBuilder.AppendLine("      用它当 AES-256 密钥解密同目录的 档案.flag, 即得 flag。");
				stringBuilder.AppendLine("      档案.flag 的文件头里也存着本次回响码, 不会拿错。");
				stringBuilder.AppendLine("      回响码与本次演奏绑定, 每次通关都不同。");
				File.WriteAllText(Path.Combine(text, "回响.txt"), stringBuilder.ToString(), Encoding.UTF8);
			}
			catch
			{
			}
		}

		// Token: 0x0600007A RID: 122 RVA: 0x00008588 File Offset: 0x00006788
		private static string FormatEcho(string s)
		{
			if (string.IsNullOrEmpty(s) || s.Length != 16)
			{
				return s ?? "";
			}
			return string.Concat(new string[]
			{
				s.Substring(0, 4),
				"-",
				s.Substring(4, 4),
				"-",
				s.Substring(8, 4),
				"-",
				s.Substring(12, 4)
			});
		}

		// Token: 0x0600007B RID: 123 RVA: 0x00008604 File Offset: 0x00006804
		private Texture2D MakePlanetTexture(Color light, Color dark)
		{
			int num = 128;
			Texture2D texture2D = new Texture2D(num, num, 4, false);
			texture2D.wrapMode = 1;
			Color[] array = new Color[num * num];
			Vector2 vector;
			vector..ctor(0.5f, 0.5f);
			for (int i = 0; i < num; i++)
			{
				for (int j = 0; j < num; j++)
				{
					float num2 = ((float)j + 0.5f) / (float)num;
					float num3 = ((float)i + 0.5f) / (float)num;
					float num4 = Vector2.Distance(new Vector2(num2, num3), vector) / 0.5f;
					float num5 = Mathf.Clamp01(1f - num4);
					num5 = Mathf.SmoothStep(0f, 1f, num5);
					float num6 = Mathf.Clamp01(0.35f + 0.65f * (1f - num4));
					float num7 = Mathf.Clamp01(1f - Vector2.Distance(new Vector2(num2, num3), new Vector2(0.36f, 0.34f)) / 0.18f);
					num7 *= num7;
					Color color = Color.Lerp(dark, light, num6);
					color = Color.Lerp(color, Color.white, num7 * 0.65f);
					color.a = num5;
					array[i * num + j] = color;
				}
			}
			texture2D.SetPixels(array);
			texture2D.Apply();
			return texture2D;
		}

		// Token: 0x0600007C RID: 124 RVA: 0x0000875C File Offset: 0x0000695C
		private Texture2D MakeGlowTexture()
		{
			int num = 128;
			Texture2D texture2D = new Texture2D(num, num, 4, false);
			texture2D.wrapMode = 1;
			Color[] array = new Color[num * num];
			for (int i = 0; i < num; i++)
			{
				for (int j = 0; j < num; j++)
				{
					float num2 = ((float)j + 0.5f) / (float)num;
					float num3 = ((float)i + 0.5f) / (float)num;
					float num4 = Vector2.Distance(new Vector2(num2, num3), new Vector2(0.5f, 0.5f)) / 0.5f;
					float num5 = Mathf.Clamp01(1f - num4);
					num5 = num5 * num5 * num5;
					array[i * num + j] = new Color(1f, 1f, 1f, num5);
				}
			}
			texture2D.SetPixels(array);
			texture2D.Apply();
			return texture2D;
		}

		// Token: 0x0600007D RID: 125 RVA: 0x00008834 File Offset: 0x00006A34
		private Texture2D MakeVignetteTexture()
		{
			int num = 256;
			Texture2D texture2D = new Texture2D(num, num, 4, false);
			texture2D.wrapMode = 1;
			Color[] array = new Color[num * num];
			for (int i = 0; i < num; i++)
			{
				for (int j = 0; j < num; j++)
				{
					float num2 = ((float)j + 0.5f) / (float)num;
					float num3 = ((float)i + 0.5f) / (float)num;
					float num4 = Mathf.Clamp01(Vector2.Distance(new Vector2(num2, num3), new Vector2(0.5f, 0.5f)) / 0.72f);
					num4 = Mathf.SmoothStep(0f, 1f, num4) * 0.55f;
					array[i * num + j] = new Color(0f, 0f, 0f, num4);
				}
			}
			texture2D.SetPixels(array);
			texture2D.Apply();
			return texture2D;
		}

		// Token: 0x0600007E RID: 126 RVA: 0x00008914 File Offset: 0x00006B14
		private void LoadCover()
		{
			string[] array = new string[] { "intro.jpg", "cover_v4.jpg" };
			for (int i = 0; i < array.Length; i++)
			{
				string text = Path.Combine(Application.streamingAssetsPath, array[i]);
				if (File.Exists(text))
				{
					try
					{
						byte[] array2 = File.ReadAllBytes(text);
						Texture2D texture2D = new Texture2D(2, 2, 4, false);
						if (ImageConversion.LoadImage(texture2D, array2))
						{
							this.coverTex = texture2D;
							break;
						}
					}
					catch
					{
					}
				}
			}
		}

		// Token: 0x0600007F RID: 127 RVA: 0x00008998 File Offset: 0x00006B98
		private void OnGUI()
		{
			if (this.font == null)
			{
				return;
			}
			float num = Mathf.Min((float)Screen.width / 1600f, (float)Screen.height / 900f);
			float num2 = ((float)Screen.width - 1600f * num) * 0.5f;
			float num3 = ((float)Screen.height - 900f * num) * 0.5f;
			GUI.matrix = Matrix4x4.TRS(new Vector3(num2, num3, 0f), Quaternion.identity, new Vector3(num, num, 1f));
			if (!this.loaded)
			{
				GUI.Label(new Rect(0f, 420f, 1600f, 40f), "正在加载音频...", this.stSub);
				return;
			}
			if (!this.started)
			{
				this.DrawIntro();
				return;
			}
			if (this.countdown)
			{
				this.DrawPanel(0.55f);
				int num4 = Mathf.Max(1, Mathf.CeilToInt(this.countdownT / (60f / this.L.bpm)));
				GUI.Label(new Rect(0f, 340f, 1600f, 100f), num4.ToString(), this.stBig);
				GUI.Label(new Rect(0f, 460f, 1600f, 30f), "READY", this.stSub);
				return;
			}
			if (this.paused)
			{
				this.DrawPanel(0.55f);
				GUI.Label(new Rect(0f, 360f, 1600f, 80f), "暂停", this.stBig);
				GUI.Label(new Rect(0f, 460f, 1600f, 30f), "Esc 继续 · R 重开", this.stSub);
				return;
			}
			if (this.failed)
			{
				this.DrawEnd(false);
				return;
			}
			if (this.finished)
			{
				this.DrawEnd(true);
				return;
			}
			this.DrawHud();
			this.DrawHitText();
		}

		// Token: 0x06000080 RID: 128 RVA: 0x00008B84 File Offset: 0x00006D84
		private void DrawIntro()
		{
			float num = ((this.introPhase == 1) ? Mathf.Clamp01(1f - this.introOutT / 0.35f) : 1f);
			float num2 = Mathf.Clamp01(this.introT / 0.7f);
			float num3 = Mathf.Clamp01((this.introT - 0.2f) / 0.6f);
			float num4 = Mathf.Clamp01((this.introT - 0.55f) / 0.6f);
			float num5 = Mathf.Clamp01((this.introT - 1f) / 0.5f);
			Matrix4x4 matrix = GUI.matrix;
			GUI.color = new Color(0.015f, 0.025f, 0.045f, 0.66f * num);
			GUI.DrawTexture(new Rect(0f, 0f, 1600f, 900f), this.white);
			GUI.color = Color.white;
			if (this.coverTex != null)
			{
				float num6 = (1f - num2) * 210f;
				Rect rect;
				rect..ctor(880f + num6, 150f, 560f, 315f);
				GUIUtility.RotateAroundPivot(-14f + 10.5f * num2, rect.center);
				GUI.color = new Color(0f, 0f, 0f, 0.6f * num2 * num);
				GUI.DrawTexture(new Rect(rect.x + 10f, rect.y + 12f, rect.width, rect.height), this.white);
				GUI.color = new Color(1f, 1f, 1f, num2 * num);
				GUI.DrawTexture(rect, this.coverTex);
				GUI.color = Color.white;
				GUI.matrix = matrix;
			}
			Vector2 vector;
			vector..ctor(430f, 356f);
			GUIUtility.RotateAroundPivot(-6f, vector);
			Rect rect2;
			rect2..ctor(150f - (1f - num3) * 250f, 296f, 620f, 118f);
			GUI.color = new Color(0.02f, 0.035f, 0.055f, 0.8f * num3 * num);
			GUI.DrawTexture(rect2, this.white);
			GUI.color = new Color(0.42f, 0.86f, 0.95f, 0.75f * num3 * num);
			GUI.DrawTexture(new Rect(rect2.x, rect2.yMax - 2f, rect2.width, 2f), this.white);
			GUI.color = Color.white;
			GUIStyle guistyle = new GUIStyle(this.stTitle);
			guistyle.alignment = 3;
			guistyle.fontSize = 48;
			guistyle.normal.textColor = new Color(1f, 1f, 1f, num4 * num);
			GUI.Label(new Rect(rect2.x + 34f, rect2.y + 12f, 420f, 62f), "旧世新生", guistyle);
			GUIStyle guistyle2 = new GUIStyle(this.stSub);
			guistyle2.alignment = 3;
			guistyle2.normal.textColor = new Color(0.72f, 0.82f, 0.9f, num4 * num);
			GUI.Label(new Rect(rect2.x + 36f, rect2.y + 70f, 420f, 30f), "AI-assisted Original", guistyle2);
			Rect rect3;
			rect3..ctor(rect2.x + rect2.width + 22f, rect2.y - 20f, 104f, 152f);
			GUI.color = new Color(1f, 1f, 1f, 0.94f * num3 * num);
			GUI.DrawTexture(rect3, this.white);
			GUI.color = new Color(0.05f, 0.08f, 0.11f, num4 * num);
			GUIStyle guistyle3 = new GUIStyle(this.stTitle);
			guistyle3.alignment = 1;
			guistyle3.fontSize = 54;
			guistyle3.normal.textColor = new Color(0.05f, 0.08f, 0.11f, num4 * num);
			GUI.Label(new Rect(rect3.x, rect3.y + 18f, rect3.width, 66f), "7", guistyle3);
			GUIStyle guistyle4 = new GUIStyle(this.stSmall);
			guistyle4.alignment = 1;
			guistyle4.normal.textColor = new Color(0.05f, 0.08f, 0.11f, num4 * num);
			GUI.Label(new Rect(rect3.x, rect3.y + 88f, rect3.width, 26f), "HARD", guistyle4);
			GUI.color = Color.white;
			GUI.matrix = matrix;
			float num7 = 152f;
			GUIStyle guistyle5 = new GUIStyle(this.stLabel);
			guistyle5.alignment = 3;
			guistyle5.normal.textColor = new Color(0.68f, 0.78f, 0.88f, num);
			GUIStyle guistyle6 = new GUIStyle(this.stText);
			guistyle6.alignment = 3;
			guistyle6.normal.textColor = new Color(0.9f, 0.95f, 1f, num);
			GUI.Label(new Rect(num7, 470f, 120f, 24f), "Chart", guistyle5);
			GUI.Label(new Rect(num7 + 110f, 468f, 520f, 26f), "AI-assisted Original · " + this.TotalFloors.ToString() + " tiles", guistyle6);
			GUI.Label(new Rect(num7, 502f, 120f, 24f), "Music", guistyle5);
			GUI.Label(new Rect(num7 + 110f, 500f, 520f, 26f), "AI-assisted Original", guistyle6);
			GUI.Label(new Rect(num7, 534f, 120f, 24f), "Illustration", guistyle5);
			GUI.Label(new Rect(num7 + 110f, 532f, 520f, 26f), "旧世新生 · A DANCE OF FIRE AND ICE", guistyle6);
			GUIStyle guistyle7 = new GUIStyle(this.stSmall);
			guistyle7.fontSize = 17;
			guistyle7.normal.textColor = new Color(0.85f, 0.92f, 0.98f, num5 * num);
			GUI.Label(new Rect(60f, 822f, 1400f, 26f), "Tip: 小球转到菱形节点时按 空格 / 回车 / Z / 点击 击打；遇到双押 / 长按 / 中旋时, 屏幕上会提前提示", guistyle7);
			Rect rect4 = new Rect(1330f, 786f, 200f, 56f);
			GUI.color = new Color(1f, 1f, 1f, 0.92f * num);
			GUI.DrawTexture(rect4, this.white);
			GUI.color = Color.white;
			GUI.Label(rect4, "开始 · 空格", new GUIStyle(this.stButtonText)
			{
				normal = 
				{
					textColor = new Color(0.04f, 0.09f, 0.13f, num)
				}
			});
			if (GUI.Button(rect4, "", GUIStyle.none) && this.introPhase == 0)
			{
				this.introPhase = 1;
			}
		}

		// Token: 0x06000081 RID: 129 RVA: 0x000092DC File Offset: 0x000074DC
		private void DrawHud()
		{
			int num = LevelLoader.SectionAt(this.L, this.t);
			SectionData sectionData = this.L.sections[Mathf.Clamp(num, 0, this.L.sections.Length - 1)];
			Color color = LevelLoader.Hex(sectionData.color);
			GUI.color = new Color(color.r, color.g, color.b, 0.55f);
			GUI.DrawTexture(new Rect(0f, 0f, 1600f, 2f), this.white);
			GUI.color = Color.white;
			GUI.Label(new Rect(32f, 24f, 600f, 30f), "旧世新生", this.stHud);
			GUI.Label(new Rect(33f, 54f, 700f, 22f), string.Concat(new string[]
			{
				sectionData.name,
				"   ·   ",
				(this.floorIndex + 1).ToString(),
				" / ",
				this.TotalFloors.ToString()
			}), this.stSmall);
			if (this.combo >= 3)
			{
				GUIStyle guistyle = new GUIStyle(this.stSmall);
				guistyle.alignment = 4;
				guistyle.fontSize = 16;
				guistyle.normal.textColor = new Color(1f, 1f, 1f, 0.55f);
				GUI.Label(new Rect(0f, 28f, 1600f, 22f), this.combo.ToString() + " COMBO", guistyle);
			}
			Color color2;
			string text = this.NextNoteHint(out color2);
			if (!string.IsNullOrEmpty(text))
			{
				GUIStyle guistyle2 = new GUIStyle(this.stSmall);
				guistyle2.alignment = 4;
				guistyle2.fontSize = 19;
				guistyle2.fontStyle = 1;
				guistyle2.normal.textColor = color2;
				GUI.Label(new Rect(0f, 52f, 1600f, 26f), text, guistyle2);
			}
			GUI.Label(new Rect(1318f, 24f, 250f, 30f), (this.Accuracy() * 100f).ToString("0.00") + "%", this.stHudR);
			GUI.Label(new Rect(1318f, 54f, 250f, 22f), this.t.ToString("0.0") + " / " + this.L.audioSeconds.ToString("0.0") + "s", this.stSmallR);
		}

		// Token: 0x06000082 RID: 130 RVA: 0x00009598 File Offset: 0x00007798
		private string NextNoteHint(out Color col)
		{
			col = Color.white;
			if (this.hitFloors == null || this.L.floors == null)
			{
				return "";
			}
			string text = "";
			Color color = Color.white;
			for (int i = Mathf.Max(0, this.floorIndex - 1); i < this.L.floors.Length; i++)
			{
				if (!this.hitFloors[i])
				{
					FloorData floorData = this.L.floors[i];
					float num = this.FloorEnd(i) - this.t;
					if ((floorData.spin != 0 || floorData.pseudo != 0 || floorData.hold > 0f) && num <= 2.5f)
					{
						if (floorData.spin != 0)
						{
							text = "中旋 · 星球原地转一圈，这一格不用按";
							color..ctor(1f, 1f, 1f, 0.85f);
							break;
						}
						if (floorData.pseudo != 0)
						{
							text = "双押 · 空格 / 回车 / Z / 点击  与  X  一起按";
							color..ctor(0.85f, 0.55f, 1f, 0.95f);
							break;
						}
						text = "长按 · 打中后继续按住";
						color..ctor(0.55f, 0.95f, 1f, 0.95f);
						break;
					}
					else if (num > 2.5f)
					{
						break;
					}
				}
			}
			if (string.IsNullOrEmpty(text) && this.hitFloors2 != null && this.L.floors2 != null)
			{
				int j = Mathf.Max(0, this.floorIndex2 - 1);
				while (j < this.L.floors2.Length)
				{
					if (!this.hitFloors2[j])
					{
						if (this.FloorEnd2(j) - this.t <= 2.5f)
						{
							text = "紫星球 · 反拍出招，两条链同时打";
							color..ctor(0.8f, 0.45f, 1f, 0.95f);
							break;
						}
						break;
					}
					else
					{
						j++;
					}
				}
			}
			col = color;
			return text;
		}

		// Token: 0x06000083 RID: 131 RVA: 0x00009774 File Offset: 0x00007974
		private void DrawHitText()
		{
			float num = (Time.time - this.hitTextT) / 0.55f;
			if (num < 0f || num > 1f || string.IsNullOrEmpty(this.hitText))
			{
				return;
			}
			Color color = this.hitColor;
			color.a = 1f - num;
			GUIStyle guistyle = new GUIStyle(this.stBig);
			guistyle.fontSize = 52;
			guistyle.normal.textColor = color;
			GUI.Label(new Rect(0f, 288f, 1600f, 70f), this.hitText, guistyle);
		}

		// Token: 0x06000084 RID: 132 RVA: 0x0000980C File Offset: 0x00007A0C
		private void DrawEnd(bool won)
		{
			this.DrawPanel(won ? 0.8f : 0.84f);
			Color color = (won ? new Color(0.45f, 0.92f, 1f) : new Color(1f, 0.45f, 0.45f));
			GUIStyle guistyle = new GUIStyle(this.stTitle);
			guistyle.alignment = 3;
			guistyle.fontSize = 34;
			guistyle.normal.textColor = new Color(1f, 1f, 1f, 1f);
			GUI.Label(new Rect(56f, 40f, 760f, 46f), "旧世新生", guistyle);
			GUIStyle guistyle2 = new GUIStyle(this.stSmall);
			guistyle2.alignment = 3;
			guistyle2.fontSize = 15;
			guistyle2.normal.textColor = new Color(0.62f, 0.72f, 0.8f, 1f);
			GUI.Label(new Rect(58f, 84f, 760f, 24f), "AI-assisted Original  ·  " + this.TotalFloors.ToString() + " tiles  ·  BPM " + this.L.bpm.ToString("0.00"), guistyle2);
			this.DrawDiffBadge(new Rect(58f, 128f, 92f, 132f), 1f);
			GUIStyle guistyle3 = new GUIStyle(this.stBig);
			guistyle3.fontSize = 52;
			guistyle3.alignment = 3;
			guistyle3.normal.textColor = color;
			GUI.Label(new Rect(186f, 132f, 520f, 70f), won ? "通关" : "失败", guistyle3);
			GUI.Label(new Rect(188f, 198f, 520f, 26f), won ? "CLEAR" : "FAIL", this.stSub);
			int num = (int)(1000000f * this.Accuracy());
			if (this.cFm == 0)
			{
				num += 50000;
			}
			if (won && this.autoplayUsed)
			{
				num = 0;
			}
			GUIStyle guistyle4 = new GUIStyle(this.stLabel);
			guistyle4.alignment = 3;
			guistyle4.fontSize = 14;
			guistyle4.normal.textColor = new Color(0.55f, 0.66f, 0.74f, 1f);
			GUIStyle guistyle5 = new GUIStyle(this.stText);
			guistyle5.alignment = 3;
			guistyle5.fontSize = 22;
			guistyle5.normal.textColor = new Color(0.93f, 0.97f, 1f, 1f);
			GUIStyle guistyle6 = new GUIStyle(this.stText);
			guistyle6.alignment = 3;
			guistyle6.fontSize = 46;
			guistyle6.fontStyle = 1;
			guistyle6.normal.textColor = new Color(1f, 1f, 1f, 1f);
			GUI.Label(new Rect(188f, 246f, 300f, 22f), "SCORE", guistyle4);
			GUI.Label(new Rect(188f, 268f, 520f, 58f), num.ToString("N0"), guistyle6);
			GUI.Label(new Rect(188f, 336f, 300f, 22f), "MAX COMBO", guistyle4);
			GUI.Label(new Rect(188f, 358f, 300f, 28f), this.bestCombo.ToString(), guistyle5);
			GUI.Label(new Rect(188f, 396f, 300f, 22f), "ACCURACY", guistyle4);
			GUI.Label(new Rect(188f, 418f, 300f, 28f), (this.Accuracy() * 100f).ToString("0.00") + "%", guistyle5);
			GUI.Label(new Rect(430f, 336f, 300f, 22f), "XACCURACY", guistyle4);
			GUI.Label(new Rect(430f, 358f, 300f, 28f), (this.XAccuracy() * 100f).ToString("0.00") + "%", guistyle5);
			GUI.Label(new Rect(430f, 396f, 300f, 22f), "MISS", guistyle4);
			GUI.Label(new Rect(430f, 418f, 300f, 28f), this.cFm.ToString(), guistyle5);
			int num2 = 4;
			float num3 = 500f;
			GUI.color = new Color(color.r, color.g, color.b, 0.35f);
			GUI.DrawTexture(new Rect(58f, num3 - 14f, 720f, 1f), this.white);
			GUI.color = Color.white;
			string[] array = new string[] { "PERFECT", "GREAT", "GOOD", "MISS" };
			int[] array2 = new int[]
			{
				this.cX + this.cPm + this.cPp,
				this.cEp,
				this.cLp,
				this.cFm
			};
			for (int i = 0; i < num2; i++)
			{
				float num4 = num3 + (float)i * 34f;
				GUI.Label(new Rect(58f, num4, 220f, 26f), array[i], this.stLabel);
				GUIStyle guistyle7 = new GUIStyle(this.stText);
				guistyle7.alignment = 5;
				guistyle7.fontSize = 18;
				guistyle7.normal.textColor = ((i == 3) ? new Color(1f, 0.5f, 0.5f, 1f) : new Color(0.93f, 0.97f, 1f, 1f));
				GUI.Label(new Rect(280f, num4, 120f, 26f), array2[i].ToString(), guistyle7);
			}
			float num5 = 830f;
			GUI.color = new Color(color.r, color.g, color.b, 0.85f);
			GUI.DrawTexture(new Rect(num5, 470f, 3f, 132f), this.white);
			GUI.color = Color.white;
			GUI.Label(new Rect(num5 + 20f, 470f, 300f, 24f), "回响码 / ECHO", guistyle4);
			GUIStyle guistyle8 = new GUIStyle(this.stHud);
			guistyle8.alignment = 3;
			guistyle8.fontSize = 26;
			guistyle8.normal.textColor = new Color(1f, 1f, 1f, 1f);
			GUI.Label(new Rect(num5 + 20f, 494f, 460f, 32f), GameController.FormatEcho(this.echoCode), guistyle8);
			GUI.Label(new Rect(num5 + 20f, 536f, 300f, 24f), "档案 / ARCHIVE", guistyle4);
			if (!string.IsNullOrEmpty(this.flagText))
			{
				GUIStyle guistyle9 = new GUIStyle(this.stText);
				guistyle9.alignment = 3;
				guistyle9.fontSize = 19;
				guistyle9.normal.textColor = new Color(0.55f, 0.98f, 0.88f, 1f);
				GUI.Label(new Rect(num5 + 20f, 560f, 470f, 30f), "档案已解锁 · 见同目录 档案.flag", guistyle9);
			}
			else
			{
				GUIStyle guistyle10 = new GUIStyle(this.stText);
				guistyle10.alignment = 3;
				guistyle10.fontSize = 17;
				guistyle10.normal.textColor = new Color(1f, 0.62f, 0.55f, 1f);
				GUI.Label(new Rect(num5 + 20f, 560f, 470f, 30f), this.resultNote, guistyle10);
			}
			if (this.perfectEcho)
			{
				GUIStyle guistyle11 = new GUIStyle(this.stText);
				guistyle11.alignment = 3;
				guistyle11.fontSize = 19;
				guistyle11.fontStyle = 1;
				guistyle11.normal.textColor = new Color(1f, 0.84f, 0.35f, 1f);
				GUI.Label(new Rect(num5 + 20f, 588f, 470f, 26f), "★ 完美回响 · 全程 PERFECT", guistyle11);
			}
			GUI.Label(new Rect(num5, 616f, 700f, 22f), "密钥 = SHA256(九段颜色 + \"|\" + 本次回响码) → 解密 档案.flag", this.stSmall);
			if (this.coverTex != null)
			{
				Matrix4x4 matrix = GUI.matrix;
				Rect rect;
				rect..ctor(1390f, 150f, 300f, 169f);
				GUIUtility.RotateAroundPivot(-4f, rect.center);
				GUI.color = new Color(0f, 0f, 0f, 0.55f);
				GUI.DrawTexture(new Rect(rect.x + 7f, rect.y + 9f, rect.width, rect.height), this.white);
				GUI.color = Color.white;
				GUI.DrawTexture(rect, this.coverTex);
				GUI.matrix = matrix;
			}
			Rect rect2 = new Rect(1300f, 782f, 240f, 58f);
			GUI.color = new Color(1f, 1f, 1f, 0.94f);
			GUI.DrawTexture(rect2, this.white);
			GUI.color = Color.white;
			GUIStyle guistyle12 = new GUIStyle(this.stButtonText);
			guistyle12.normal.textColor = new Color(0.04f, 0.09f, 0.13f, 1f);
			GUI.Label(rect2, won ? "继续 · 空格" : "重试 · R", guistyle12);
			GUI.Label(new Rect(56f, 812f, 700f, 26f), "空格 / 回车 / R 再来一次", this.stSmall);
		}

		// Token: 0x06000085 RID: 133 RVA: 0x0000A264 File Offset: 0x00008464
		private void DrawDiffBadge(Rect r, float alpha)
		{
			GUI.color = new Color(1f, 1f, 1f, 0.94f * alpha);
			GUI.DrawTexture(r, this.white);
			GUI.color = new Color(0.05f, 0.08f, 0.11f, alpha);
			GUIStyle guistyle = new GUIStyle(this.stTitle);
			guistyle.alignment = 1;
			guistyle.fontSize = 46;
			guistyle.normal.textColor = new Color(0.05f, 0.08f, 0.11f, alpha);
			GUI.Label(new Rect(r.x, r.y + 14f, r.width, 58f), "7", guistyle);
			GUIStyle guistyle2 = new GUIStyle(this.stSmall);
			guistyle2.alignment = 1;
			guistyle2.fontSize = 15;
			guistyle2.normal.textColor = new Color(0.05f, 0.08f, 0.11f, alpha);
			GUI.Label(new Rect(r.x, r.y + 76f, r.width, 24f), "HARD", guistyle2);
			GUI.color = Color.white;
		}

		// Token: 0x06000086 RID: 134 RVA: 0x0000A398 File Offset: 0x00008598
		private void DrawPanel(float alpha)
		{
			GUI.color = new Color(0f, 0f, 0f, alpha);
			GUI.DrawTexture(new Rect(0f, 0f, 1600f, 900f), this.white);
			GUI.color = Color.white;
		}

		// Token: 0x06000087 RID: 135 RVA: 0x0000A3F0 File Offset: 0x000085F0
		private float Accuracy()
		{
			int num = this.cX + this.cPm + this.cPp;
			int num2 = this.cEp + this.cLp;
			int num3 = this.cX + this.cPm + this.cPp + this.cEp + this.cLp + this.cVe + this.cVl + this.cTe + this.cTl + this.cFm;
			if (num3 <= 0)
			{
				return 1f;
			}
			return Mathf.Clamp01((float)(num + num2) / (float)num3 + (float)num * 0.0001f);
		}

		// Token: 0x06000088 RID: 136 RVA: 0x0000A488 File Offset: 0x00008688
		private float XAccuracy()
		{
			float num = (float)(this.cX + this.cPm + this.cPp) + 0.75f * (float)(this.cEp + this.cLp) + 0.4f * (float)(this.cVe + this.cVl) + 0.2f * (float)(this.cTe + this.cTl) + 0.2f * (float)this.cFm;
			int num2 = this.cX + this.cPm + this.cPp + this.cEp + this.cLp + this.cVe + this.cVl + this.cTe + this.cTl + this.cFm;
			if (num2 <= 0)
			{
				return 1f;
			}
			return Mathf.Clamp01(num / (float)num2);
		}

		// Token: 0x06000089 RID: 137 RVA: 0x0000A554 File Offset: 0x00008754
		private void OnDestroy()
		{
			if (this.videoRT != null)
			{
				this.videoRT.Release();
				Object.Destroy(this.videoRT);
			}
			if (this.blurRTa != null)
			{
				this.blurRTa.Release();
				Object.Destroy(this.blurRTa);
			}
			if (this.blurRTb != null)
			{
				this.blurRTb.Release();
				Object.Destroy(this.blurRTb);
			}
			if (this.blurMat != null)
			{
				Object.Destroy(this.blurMat);
			}
		}

		// Token: 0x0400004A RID: 74
		private const float DesignW = 1600f;

		// Token: 0x0400004B RID: 75
		private const float DesignH = 900f;

		// Token: 0x0400004C RID: 76
		private const int BgLayer = 30;

		// Token: 0x0400004D RID: 77
		private const float VideoBlurRadius = 5f;

		// Token: 0x0400004E RID: 78
		private LevelData L;

		// Token: 0x0400004F RID: 79
		private AudioSource audio;

		// Token: 0x04000050 RID: 80
		private AudioSource hitSource;

		// Token: 0x04000051 RID: 81
		private AudioClip hitClip;

		// Token: 0x04000052 RID: 82
		private VideoPlayer video;

		// Token: 0x04000053 RID: 83
		private RenderTexture videoRT;

		// Token: 0x04000054 RID: 84
		private RenderTexture blurRTa;

		// Token: 0x04000055 RID: 85
		private RenderTexture blurRTb;

		// Token: 0x04000056 RID: 86
		private Material blurMat;

		// Token: 0x04000057 RID: 87
		private Camera cam;

		// Token: 0x04000058 RID: 88
		private Camera bgCam;

		// Token: 0x04000059 RID: 89
		private Transform pA;

		// Token: 0x0400005A RID: 90
		private Transform pB;

		// Token: 0x0400005B RID: 91
		private Transform pC;

		// Token: 0x0400005C RID: 92
		private Transform gA;

		// Token: 0x0400005D RID: 93
		private Transform gB;

		// Token: 0x0400005E RID: 94
		private Transform gC;

		// Token: 0x0400005F RID: 95
		private TrailRenderer tA;

		// Token: 0x04000060 RID: 96
		private TrailRenderer tB;

		// Token: 0x04000061 RID: 97
		private TrailRenderer tC;

		// Token: 0x04000062 RID: 98
		private LineRenderer rA;

		// Token: 0x04000063 RID: 99
		private LineRenderer rB;

		// Token: 0x04000064 RID: 100
		private LineRenderer rC;

		// Token: 0x04000065 RID: 101
		private Texture2D texRed;

		// Token: 0x04000066 RID: 102
		private Texture2D texBlue;

		// Token: 0x04000067 RID: 103
		private Texture2D texPurple;

		// Token: 0x04000068 RID: 104
		private Texture2D glowTex;

		// Token: 0x04000069 RID: 105
		private Texture2D vignetteTex;

		// Token: 0x0400006A RID: 106
		private int pseudoFloor = -1;

		// Token: 0x0400006B RID: 107
		private int pseudoMask;

		// Token: 0x0400006C RID: 108
		private int holdFloor = -1;

		// Token: 0x0400006D RID: 109
		private float holdUntil;

		// Token: 0x0400006E RID: 110
		private Font font;

		// Token: 0x0400006F RID: 111
		private Texture2D white;

		// Token: 0x04000070 RID: 112
		private GUIStyle stTitle;

		// Token: 0x04000071 RID: 113
		private GUIStyle stSub;

		// Token: 0x04000072 RID: 114
		private GUIStyle stSmall;

		// Token: 0x04000073 RID: 115
		private GUIStyle stButton;

		// Token: 0x04000074 RID: 116
		private GUIStyle stHud;

		// Token: 0x04000075 RID: 117
		private GUIStyle stBig;

		// Token: 0x04000076 RID: 118
		private GUIStyle stText;

		// Token: 0x04000077 RID: 119
		private GUIStyle stLabel;

		// Token: 0x04000078 RID: 120
		private GUIStyle stHudR;

		// Token: 0x04000079 RID: 121
		private GUIStyle stSmallR;

		// Token: 0x0400007A RID: 122
		private GUIStyle stButtonText;

		// Token: 0x0400007B RID: 123
		private Material glass;

		// Token: 0x0400007C RID: 124
		private Material glowMat;

		// Token: 0x0400007D RID: 125
		private Material shadowMat;

		// Token: 0x0400007E RID: 126
		private TrackView track;

		// Token: 0x0400007F RID: 127
		private bool loaded;

		// Token: 0x04000080 RID: 128
		private bool started;

		// Token: 0x04000081 RID: 129
		private bool countdown;

		// Token: 0x04000082 RID: 130
		private bool playing;

		// Token: 0x04000083 RID: 131
		private bool failed;

		// Token: 0x04000084 RID: 132
		private bool finished;

		// Token: 0x04000085 RID: 133
		private bool paused;

		// Token: 0x04000086 RID: 134
		private bool activeA = true;

		// Token: 0x04000087 RID: 135
		private bool pendingWin;

		// Token: 0x04000088 RID: 136
		private Texture2D coverTex;

		// Token: 0x04000089 RID: 137
		private int introPhase;

		// Token: 0x0400008A RID: 138
		private float introT;

		// Token: 0x0400008B RID: 139
		private float introOutT;

		// Token: 0x0400008C RID: 140
		private bool videoReady;

		// Token: 0x0400008D RID: 141
		private float countdownT;

		// Token: 0x0400008E RID: 142
		private float t;

		// Token: 0x0400008F RID: 143
		private float startWall;

		// Token: 0x04000090 RID: 144
		private int floorIndex;

		// Token: 0x04000091 RID: 145
		private int lastHitFloor = -1;

		// Token: 0x04000092 RID: 146
		private bool[] hitFloors;

		// Token: 0x04000093 RID: 147
		private bool[] hitFloors2;

		// Token: 0x04000094 RID: 148
		private int floorIndex2 = -1;

		// Token: 0x04000095 RID: 149
		private int cX;

		// Token: 0x04000096 RID: 150
		private int cPm;

		// Token: 0x04000097 RID: 151
		private int cPp;

		// Token: 0x04000098 RID: 152
		private int cEp;

		// Token: 0x04000099 RID: 153
		private int cLp;

		// Token: 0x0400009A RID: 154
		private int cVe;

		// Token: 0x0400009B RID: 155
		private int cVl;

		// Token: 0x0400009C RID: 156
		private int cTe;

		// Token: 0x0400009D RID: 157
		private int cTl;

		// Token: 0x0400009E RID: 158
		private int cFm;

		// Token: 0x0400009F RID: 159
		private int deaths;

		// Token: 0x040000A0 RID: 160
		private int validHits;

		// Token: 0x040000A1 RID: 161
		private int combo;

		// Token: 0x040000A2 RID: 162
		private int bestCombo;

		// Token: 0x040000A3 RID: 163
		private float overload;

		// Token: 0x040000A4 RID: 164
		private string hitText = "";

		// Token: 0x040000A5 RID: 165
		private float hitTextT = -10f;

		// Token: 0x040000A6 RID: 166
		private Color hitColor = Color.white;

		// Token: 0x040000A7 RID: 167
		public bool NoFail;

		// Token: 0x040000A8 RID: 168
		public bool Autoplay;

		// Token: 0x040000A9 RID: 169
		private bool shotMode;

		// Token: 0x040000AA RID: 170
		private int shotIndex;

		// Token: 0x040000AB RID: 171
		private float shotTimer;

		// Token: 0x040000AC RID: 172
		private bool forceValid;

		// Token: 0x040000AD RID: 173
		private bool endScreen;

		// Token: 0x040000AE RID: 174
		private bool trace;

		// Token: 0x040000AF RID: 175
		private bool autoplayUsed;

		// Token: 0x040000B0 RID: 176
		private string echoCode = "";

		// Token: 0x040000B1 RID: 177
		private string flagText = "";

		// Token: 0x040000B2 RID: 178
		private string resultNote = "";

		// Token: 0x040000B3 RID: 179
		private bool perfectEcho;

		// Token: 0x040000B4 RID: 180
		private string sessionNonce = "";

		// Token: 0x040000B5 RID: 181
		private readonly StringBuilder runLog = new StringBuilder();

		// Token: 0x040000B6 RID: 182
		private static readonly byte[] EchoSeed = new byte[]
		{
			157, 120, 55, 38, 36, 109, 196, 252, 183, 124,
			169, 220, 58, 45, 104, 50, 106, 75, 132, 87,
			24, 121, 125, 224, 176, 41, 172, 89, 218, 209,
			253, 232
		};

		// Token: 0x040000B7 RID: 183
		private static readonly byte[] FlagBlob = new byte[]
		{
			140, 89, 240, 216, 178, 220, 208, 130, 171, 1,
			234, 38, 168, 203, 152, 15, 64, 74, 2, 109,
			122, 61, 102, 131, 102, 244, 97, 172, 249, 139,
			133, 218, 87, 153, 46
		};

		// Token: 0x040000B8 RID: 184
		private static readonly byte[] ArchiveMagic = new byte[] { 79, 87, 70, 76, 65, 71, 49, 0 };
	}
}
