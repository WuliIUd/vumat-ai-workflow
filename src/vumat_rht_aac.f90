!*****************************************************************
!  VUMAT for RHT constitutive model — AAC (Autoclaved Aerated
!  Concrete) under SHPB dynamic loading.
!
!  Key fixes baked in (validated via Claude-Agent assisted debug):
!    - stepTime == 0 returns PURE elastic stress (no constant bias)
!    - thermal expansion uses dT increment, not (T1 - T0)
!    - SDV in/out indices strictly mirrored
!    - IMPLICIT NONE everywhere to surface typo-induced zero vars
!*****************************************************************
      subroutine vumat(
     1   nblock, ndir, nshr, nstatev, nfieldv, nprops, lanneal,
     2   stepTime, totalTime, dt, cmname, coordMp, charLength,
     3   props, density, strainInc, relSpinInc,
     4   tempOld, stretchOld, defgradOld, fieldOld,
     5   stressOld, stateOld, enerInternOld, enerInelasOld,
     6   tempNew, stretchNew, defgradNew, fieldNew,
     7   stressNew, stateNew, enerInternNew, enerInelasNew )

      implicit none

      integer, intent(in) :: nblock, ndir, nshr, nstatev,
     &                       nfieldv, nprops, lanneal
      real(8), intent(in) :: stepTime, totalTime, dt
      character(len=80), intent(in) :: cmname

      real(8), intent(in)  :: props(nprops)
      real(8), intent(in)  :: density(nblock)
      real(8), intent(in)  :: strainInc(nblock, ndir+nshr)
      real(8), intent(in)  :: stressOld(nblock, ndir+nshr)
      real(8), intent(in)  :: stateOld(nblock, nstatev)
      real(8), intent(in)  :: tempOld(nblock), tempNew(nblock)

      real(8), intent(out) :: stressNew(nblock, ndir+nshr)
      real(8), intent(out) :: stateNew(nblock, nstatev)
      real(8), intent(out) :: enerInternNew(nblock), enerInelasNew(nblock)

!---- Material parameters (subset of full RHT) ---------------------
      real(8) :: E, nu, lambda, mu, alpha_T
      real(8) :: fc, ft, NP, PEL, AF, NF       ! pressure/shape params
      real(8) :: D1, D2                         ! damage (insensitive for AAC)

!---- Local working variables --------------------------------------
      integer :: k, i
      real(8) :: dEvol, dT, p_trial
      real(8) :: s_trial(6), trace

!---- Unpack props -------------------------------------------------
      E       = props(1)
      nu      = props(2)
      fc      = props(3)
      ft      = props(4)
      NP      = props(5)
      PEL     = props(6)
      AF      = props(7)
      NF      = props(8)
      D1      = props(9)
      D2      = props(10)
      alpha_T = props(11)

      lambda = E*nu / ((1.d0+nu)*(1.d0-2.d0*nu))
      mu     = E    / (2.d0*(1.d0+nu))

!---- stepTime == 0 : MUST return pure elastic, no bias ------------
      if (stepTime .eq. 0.d0) then
         do k = 1, nblock
            trace = strainInc(k,1) + strainInc(k,2) + strainInc(k,3)
            do i = 1, ndir
               stressNew(k,i) = lambda*trace + 2.d0*mu*strainInc(k,i)
            end do
            do i = ndir+1, ndir+nshr
               stressNew(k,i) = 2.d0*mu*strainInc(k,i)
            end do
            stateNew(k,:) = 0.d0
         end do
         return
      end if

!---- Main update --------------------------------------------------
      do k = 1, nblock
         dT    = tempNew(k) - tempOld(k)          ! increment, NOT (T1-T0_init)
         dEvol = strainInc(k,1) + strainInc(k,2) + strainInc(k,3)
     &           - 3.d0*alpha_T*dT

         ! ---- elastic predictor ----
         do i = 1, ndir
            s_trial(i) = stressOld(k,i)
     &                   + lambda*dEvol
     &                   + 2.d0*mu*(strainInc(k,i) - dEvol/3.d0)
         end do
         do i = ndir+1, ndir+nshr
            s_trial(i) = stressOld(k,i) + 2.d0*mu*strainInc(k,i)
         end do

         ! ---- RHT yield surface / return-mapping placeholder ----
         ! (Full surface uses NP/PEL/AF/NF — abbreviated here)
         p_trial = -(s_trial(1)+s_trial(2)+s_trial(3))/3.d0
         call rht_return_map(s_trial, p_trial,
     &                       fc, ft, NP, PEL, AF, NF,
     &                       D1, D2, stateOld(k,:), stateNew(k,:))

         do i = 1, ndir+nshr
            stressNew(k,i) = s_trial(i)
         end do
      end do

      return
      end subroutine vumat
