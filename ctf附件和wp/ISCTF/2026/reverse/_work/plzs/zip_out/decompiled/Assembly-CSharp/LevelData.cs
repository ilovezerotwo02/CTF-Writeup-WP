using System;

namespace OldWorld
{
	// Token: 0x0200000A RID: 10
	[Serializable]
	public class LevelData
	{
		// Token: 0x040000D1 RID: 209
		public float bpm;

		// Token: 0x040000D2 RID: 210
		public float offset;

		// Token: 0x040000D3 RID: 211
		public float audioSeconds;

		// Token: 0x040000D4 RID: 212
		public float lastTime;

		// Token: 0x040000D5 RID: 213
		public FloorData[] floors;

		// Token: 0x040000D6 RID: 214
		public FloorData[] floors2;

		// Token: 0x040000D7 RID: 215
		public SectionData[] sections;

		// Token: 0x040000D8 RID: 216
		public CameraData[] cameras;

		// Token: 0x040000D9 RID: 217
		public string[] colors;
	}
}
