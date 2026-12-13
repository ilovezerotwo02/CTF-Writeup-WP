using System;
using UnityEngine;

namespace OldWorld
{
	// Token: 0x02000005 RID: 5
	public class GameBootstrap : MonoBehaviour
	{
		// Token: 0x06000041 RID: 65 RVA: 0x00004FD5 File Offset: 0x000031D5
		private void Awake()
		{
			base.gameObject.AddComponent<GameController>();
		}
	}
}
