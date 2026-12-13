using System;
using UnityEngine;

namespace OldWorld
{
	// Token: 0x0200000D RID: 13
	public static class TrackBuilder
	{
		// Token: 0x060000A8 RID: 168 RVA: 0x0000B930 File Offset: 0x00009B30
		public static TrackView Build(LevelData level, Material lineMat)
		{
			GameObject gameObject = new GameObject("Track");
			MeshFilter meshFilter = gameObject.AddComponent<MeshFilter>();
			MeshRenderer meshRenderer = gameObject.AddComponent<MeshRenderer>();
			meshRenderer.sharedMaterial = lineMat;
			meshRenderer.shadowCastingMode = 0;
			meshRenderer.receiveShadows = false;
			TrackView trackView = gameObject.AddComponent<TrackView>();
			trackView.Init(level, meshFilter);
			trackView.SetActive(0);
			return trackView;
		}
	}
}
