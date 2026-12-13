using System;
using UnityEngine;

// Token: 0x02000003 RID: 3
public struct Segment
{
	// Token: 0x1700000A RID: 10
	// (get) Token: 0x06000034 RID: 52 RVA: 0x00004EB6 File Offset: 0x000030B6
	public float x0
	{
		get
		{
			return this.start.x;
		}
	}

	// Token: 0x1700000B RID: 11
	// (get) Token: 0x06000035 RID: 53 RVA: 0x00004EC3 File Offset: 0x000030C3
	public float x1
	{
		get
		{
			return this.end.x;
		}
	}

	// Token: 0x1700000C RID: 12
	// (get) Token: 0x06000036 RID: 54 RVA: 0x00004ED0 File Offset: 0x000030D0
	public float y0
	{
		get
		{
			return this.start.y;
		}
	}

	// Token: 0x1700000D RID: 13
	// (get) Token: 0x06000037 RID: 55 RVA: 0x00004EDD File Offset: 0x000030DD
	public float y1
	{
		get
		{
			return this.end.y;
		}
	}

	// Token: 0x1700000E RID: 14
	// (get) Token: 0x06000038 RID: 56 RVA: 0x00004EEA File Offset: 0x000030EA
	public float slope
	{
		get
		{
			return (this.y1 - this.y0) / (this.x1 - this.x0);
		}
	}

	// Token: 0x06000039 RID: 57 RVA: 0x00004F07 File Offset: 0x00003107
	public Segment(Vector2 start, Vector2 end)
	{
		this.start = start;
		this.end = end;
		this.color = Color.black;
	}

	// Token: 0x0600003A RID: 58 RVA: 0x00004F22 File Offset: 0x00003122
	public Segment(Vector2 start, Vector2 end, Color color)
	{
		this.start = start;
		this.end = end;
		this.color = color;
	}

	// Token: 0x0600003B RID: 59 RVA: 0x00004F39 File Offset: 0x00003139
	public void Draw()
	{
	}

	// Token: 0x0600003C RID: 60 RVA: 0x00004F3C File Offset: 0x0000313C
	public override string ToString()
	{
		return string.Format("x0 {0} x1 {1} y0 {2} y1 {3}", new object[] { this.x0, this.x1, this.y0, this.y1 });
	}

	// Token: 0x04000047 RID: 71
	public Vector2 start;

	// Token: 0x04000048 RID: 72
	public Vector2 end;

	// Token: 0x04000049 RID: 73
	public Color color;
}
